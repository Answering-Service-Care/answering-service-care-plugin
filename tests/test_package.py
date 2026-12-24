#!/usr/bin/env python3
"""Offline checks. Not a substitute for schema, OAuth or live integration tests."""
import json
import pathlib
import re
import struct
import sys
import tempfile
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
PLUGIN = "plugins/answering-service-care"
PLUGIN_DIR = ROOT / PLUGIN
# The Claude directory accepts only these files in a plugin from an organization that
# isn't Verified, and refuses a version where any file names an image it could run.
# The one exception is the value of the manifest's icon field, which the directory
# reads for the listing logo. Every other part of the manifest is still checked.
ICON_MANIFEST = ".claude-plugin/plugin.json"
DIRECTORY_SUFFIXES = {".md", ".json", ".png"}
DIRECTORY_NAMES = {"LICENSE"}
EXPECTED_ENDPOINT = "https://mcp.answeringservicecare.com/api/v2/mcp"
EXPECTED_NAME = "answering-service-care"
EXPECTED_SKILLS = {
    "setup",
    "answering-service-care",
    "message-triage",
    "follow-ups",
    "oncall-changes",
    "contact-delivery",
    "billing-handoff",
    "message-delivery",
    "coverage-check",
    "account-and-access",
}


def read_json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def check():
    claude = read_json(f"{PLUGIN}/.claude-plugin/plugin.json")
    marketplace = read_json(".claude-plugin/marketplace.json")
    portable = read_json("plugin.json")
    cmcp = read_json(f"{PLUGIN}/.mcp.json")
    pmcp = read_json("mcp.json")
    assert claude["name"] == portable["name"] == EXPECTED_NAME
    assert claude["icon"] == "./.claude-plugin/icon.png"
    assert (PLUGIN_DIR / claude["icon"]).read_bytes()[:8] == b"\x89PNG\r\n\x1a\n", "icon must be a PNG"
    assert claude["version"] == portable["version"]
    listed = marketplace["plugins"]
    assert [p["name"] for p in listed] == [EXPECTED_NAME], listed
    assert listed[0]["source"] == f"./{PLUGIN}"
    assert listed[0]["version"] == claude["version"]
    assert portable["$schema"].endswith("plugin.schema.json")
    assert pmcp["$schema"].endswith("mcp.schema.json")
    assert portable["repository"].endswith("/answering-service-care-plugin")
    assert portable["extensions"]["com.openai"]["onboardingSkill"] == "./skills/setup/SKILL.md"
    caps = portable["extensions"]["com.openai"]["interface"]["capabilities"]
    assert caps and len(caps) <= 20 and all(len(c) <= 120 for c in caps)
    assert portable["extensions"]["com.openai"]["publication"]["countries"] == ["US"]

    for cfg in (cmcp, pmcp):
        servers = cfg["mcpServers"]
        assert set(servers) == {EXPECTED_NAME}, servers
        assert servers[EXPECTED_NAME]["url"] == EXPECTED_ENDPOINT
    assert cmcp["mcpServers"][EXPECTED_NAME]["type"] == "http"
    assert pmcp["mcpServers"][EXPECTED_NAME]["type"] == "streamable-http"
    auth = pmcp["mcpServers"][EXPECTED_NAME]["extensions"]["com.openai"]["auth"]
    assert auth == {
        "type": "oauth",
        "authorizationUrl": "https://mcp.answeringservicecare.com/oauth/authorize",
        "tokenUrl": "https://mcp.answeringservicecare.com/oauth/token",
        "registrationUrl": "https://mcp.answeringservicecare.com/oauth/register",
        "client": {"mode": "dcr"},
    }
    assert "headers" not in pmcp["mcpServers"][EXPECTED_NAME], "Public submission rejects server headers"

    # ChatGPT listing limits, and no billing in the ChatGPT listing.
    listing = portable["extensions"]["com.openai"]["interface"]
    assert len(listing["displayName"]) <= 30
    assert len(listing["shortDescription"]) <= 30
    assert len(listing["longDescription"]) <= 4000
    assert len(listing["defaultPrompt"]) <= 3
    assert all(len(p) <= 128 for p in listing["defaultPrompt"])
    assert claude["privacyPolicyUrl"] == listing["privacyPolicyURL"]
    assert listing["logo"] == "./assets/logo.png"  # in the ZIP; the build copies the icon there
    logo = PLUGIN_DIR / claude["icon"]
    width, height = struct.unpack(">II", logo.read_bytes()[16:24])
    assert logo.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n" and width == height >= 48, (width, height)
    for key in ("websiteURL", "supportURL", "privacyPolicyURL", "termsOfServiceURL"):
        assert listing[key].startswith("https://"), key
    listing_text = json.dumps([portable["description"], listing]).lower()
    for word in ("billing", "balance", "pay"):
        assert not re.search(r"\b" + word, listing_text), word

    skills_dir = PLUGIN_DIR / "skills"
    actual = {p.name for p in skills_dir.iterdir() if p.is_dir()}
    assert actual == EXPECTED_SKILLS, (actual, EXPECTED_SKILLS)
    for name in EXPECTED_SKILLS:
        data = (skills_dir / name / "SKILL.md").read_text(encoding="utf-8")
        assert data.startswith("---\n"), name
        frontmatter = data.split("---", 2)[1]
        assert re.search(r"(?m)^name:\s*" + re.escape(name) + r"\s*$", frontmatter), name
        assert re.search(r"(?m)^description:\s*\S", frontmatter), name
        assert len(frontmatter) < 1200, name

    check_workflows(lambda name: (skills_dir / name / "SKILL.md").read_text(encoding="utf-8"))
    assert not (ROOT / "claude").exists(), "No duplicate platform-specific skills"
    assert not (ROOT / "chatgpt").exists(), "No duplicate platform-specific skills"
    # The public research server is published separately; this repo's registry entry
    # is only ever the customer connector.
    server = json.loads((ROOT / "server.json").read_text(encoding="utf-8"))
    assert server["name"] == "com.answeringservicecare/client-portal", server["name"]
    assert [r["url"] for r in server["remotes"]] == [EXPECTED_ENDPOINT], server["remotes"]
    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    assert "Kauneonga LLC" in license_text
    assert "Answering Service Care" in license_text

    for path in ROOT.rglob("*"):
        if not path.is_file() or path.resolve() == pathlib.Path(__file__).resolve():
            continue
        if path.suffix in {".json", ".md", ".yml", ".py"}:
            data = path.read_text(encoding="utf-8")
            assert "BEGIN PRIVATE KEY" not in data
            assert "sk-proj-" not in data
            if path.suffix == ".json" and path.name in {".mcp.json", "mcp.json"}:
                assert "mcp.kauneonga.com" not in data
                assert "answeringservicecare.com/mcp" not in data
    check_chatgpt_package()
    check_directory_folder()
    check_gemini_extension()
    print("PASS: manifests, single skill source, endpoint, OAuth, safety checks, ChatGPT package")


def check_directory_folder():
    """The folder submitted to the Claude directory holds only files it accepts."""
    for path in sorted(p for p in PLUGIN_DIR.rglob("*") if p.is_file()):
        rel = path.relative_to(PLUGIN_DIR).as_posix()
        assert path.suffix in DIRECTORY_SUFFIXES or path.name in DIRECTORY_NAMES, rel
        assert path.name.lower() not in {"agents.md", "claude.md", "claude.local.md"}, rel
        if path.suffix != ".png":
            text = path.read_text(encoding="utf-8")
            assert not text.startswith("#!"), rel
            if rel == ICON_MANIFEST:
                manifest = json.loads(text)
                manifest.pop("icon", None)
                text = json.dumps(manifest)
            for image in PLUGIN_DIR.rglob("*.png"):
                assert image.name not in text, f"{rel} names {image.name}"
    assert (PLUGIN_DIR / "LICENSE").read_text(encoding="utf-8") == (ROOT / "LICENSE").read_text(encoding="utf-8")
    assert not (ROOT / ".claude-plugin" / "plugin.json").exists(), "Claude manifest lives in the plugin folder"
    assert not (ROOT / ".mcp.json").exists(), "Claude connector config lives in the plugin folder"


def check_gemini_extension():
    # Gemini CLI loads the MCP server without the plugin's confirmation skills, so the
    # extension is read-only: it may list only tools TOOLS.md classes as Read, and no
    # billing tool.
    ext = read_json("gemini-extension.json")
    assert ext["name"] == EXPECTED_NAME
    assert ext["version"] == read_json("plugin.json")["version"], "Gemini extension version"
    assert ext["contextFileName"] == "GEMINI.md" and (ROOT / "GEMINI.md").is_file()
    assert list(ext["mcpServers"]) == [EXPECTED_NAME]
    server = ext["mcpServers"][EXPECTED_NAME]
    assert server["httpUrl"] == EXPECTED_ENDPOINT
    tools_md = (ROOT / "docs" / "TOOLS.md").read_text(encoding="utf-8")
    read_tools = set(re.findall(r"(?m)^\| `([a-z_]+)` \|[^\n]*\| Read \|", tools_md))
    assert server["includeTools"], "Gemini extension needs a read-only allowlist"
    for tool in server["includeTools"]:
        assert tool in read_tools, f"{tool} is not a Read tool"
        assert "billing" not in tool, tool


def check_workflows(skill):
    assert EXPECTED_ENDPOINT in skill("setup")
    assert "https://answeringservicecare.com/mcp" not in skill("setup")
    calendar = skill("oncall-changes")
    assert "Preview an on-call schedule" in calendar
    assert "preview saves nothing and sends no notifications" in calendar
    assert "individual approval before each `create_calendar_event`" in calendar
    assert "`detach` and `change_child_duration`" in calendar
    assert "get one yes, and add the shifts one at a time" not in calendar
    follow = skill("follow-ups")
    assert "`call`" in follow and "`ai_outbound_call`" in follow
    assert "Omit `instructions`" in follow and "`variables`" in follow
    assert "explicit approval before each `create_to_do`" in follow
    assert "Never switch" in follow and "configured assistant" in follow
    # Claude directory policy: AI calls are single, user-approved and announced.
    assert "an AI is calling for the user's business" in follow
    assert "Never give it a repeating schedule, never add AI calls from a list" in follow
    assert "approves by itself" in follow
    manifest = read_json(PLUGIN_DIR / ".claude-plugin" / "plugin.json")
    assert "Every AI call begins by saying an AI is calling on your behalf." in manifest["description"]
    assert "Through this plugin, an AI call goes to one number" in (ROOT / "docs" / "TOOLS.md").read_text(encoding="utf-8")
    assert "Through this plugin, AI calls are placed one at a time" in (ROOT / "plugin.json").read_text(encoding="utf-8")
    for word in ("campaign", "bulk calling", "call list"):
        assert word not in manifest["description"].lower(), word
    assert "service explicitly flagged as urgent" in skill("message-triage")


def check_chatgpt_package():
    sys.path.insert(0, str(ROOT / "scripts"))
    import build_chatgpt_package

    with tempfile.TemporaryDirectory() as tmp:
        out = build_chatgpt_package.build(pathlib.Path(tmp) / "chatgpt.zip")
        with zipfile.ZipFile(out) as zf:
            names = set(zf.namelist())
            skills = {n.split("/")[1] for n in names if n.startswith("skills/")}
            assert skills == EXPECTED_SKILLS - {"billing-handoff"}, skills
            assert {"plugin.json", "mcp.json", "LICENSE", "assets/logo.png"} <= names, names
            assert not any(n.startswith(".claude-plugin/") or n == ".mcp.json" for n in names), names
            router = zf.read("skills/answering-service-care/SKILL.md").decode("utf-8")
            assert "billing-handoff" not in router
            assert "message-triage" in router
            assert zf.testzip() is None
            assert zf.read("mcp.json") == (ROOT / "mcp.json").read_bytes()

            def skill(name):
                return zf.read(f"skills/{name}/SKILL.md").decode("utf-8")

            check_workflows(skill)
            for name in skills - {"setup"}:
                assert skill(name).startswith(f"---\nname: {name}\n")
                assert "Decline healthcare workflows" in skill(name), name
                assert "Dr. " not in skill(name), name


if __name__ == "__main__":
    check()
