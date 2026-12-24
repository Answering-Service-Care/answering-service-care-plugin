# Maintaining this package

One package serves Claude and ChatGPT, using the same sign-in-protected
customer connector: `https://mcp.answeringservicecare.com/api/v2/mcp`.

Keep this repository limited to authenticated customer workflows. Do not add unrelated tools or additional service endpoints.

## Layout

| Path | Purpose |
|---|---|
| `plugins/answering-service-care/` | The Claude plugin: the folder submitted to the Claude directory |
| `plugins/answering-service-care/.claude-plugin/plugin.json` | Claude plugin identity and metadata |
| `.claude-plugin/marketplace.json` | Claude marketplace listing this plugin, so customers can install it from this repository |
| `plugins/answering-service-care/.mcp.json` | Claude connector configuration |
| `plugin.json` | Portable Agent Plugins manifest, including the ChatGPT listing |
| `mcp.json` | Portable connector configuration with the sign-in declaration |
| `plugins/answering-service-care/skills/` | One shared source of skills for Claude and ChatGPT |
| `plugins/answering-service-care/.claude-plugin/icon.png` | Claude directory icon and ChatGPT listing logo (the build ships it as `assets/logo.png`): the 512 px icon the connector already serves |
| `scripts/build_chatgpt_package.py` | Builds the ChatGPT upload ZIP |
| `docs/` | Review test cases and the release checklist |
| `tests/` | Offline structure and safety checks |

## Scope

Customer workflows only, limited to what the signed-in customer's own Client
Portal login allows: messages, To Dos, on-call schedules, escalation levels,
calendar contacts and how they're reached, and, in the Claude package only,
the balance with a secure payment-portal link.

Account membership, sign-in scopes and per-line permissions are enforced by
the server; skills never grant access. Skills confirm changes before making
them, including outbound calls, texts and emails, and check the result.

Out of scope: privileged server operations, service keys, code and log access, and taking payments.

## Claude

- Test with `claude --plugin-dir plugins/answering-service-care`.
- `claude plugin validate --strict .` checks the marketplace;
  `claude plugin validate --strict plugins/answering-service-care` checks the plugin.
- For the Claude Directory, submit this repository with plugin path
  `plugins/answering-service-care`. From an organization that isn't Verified, the
  directory accepts only Markdown, JSON, images and the license in that folder, and
  refuses a version where a file names an image, so scripts, tests and AGENTS.md stay
  outside it. The one exception is the `icon` field in the plugin's
  `.claude-plugin/plugin.json`, which the directory reads for the listing logo.

## ChatGPT

- Build the upload ZIP with `python3 scripts/build_chatgpt_package.py`
  (written to `dist/`). Submit with the **With MCP** flow, not Skills only.
- The ChatGPT package leaves out billing: OpenAI's commerce rules don't allow a
  link to pay a service bill, and ChatGPT picks up every folder under
  `skills/` in the ZIP, so the build drops `billing-handoff` and the main skill's billing
  row. The ChatGPT listing text in `plugin.json` doesn't mention billing.
- The build adds ChatGPT's general business scope to each customer workflow
  except setup, including skills that can be invoked without the router.
  Keep examples fictional and avoid patient information and clinical tasks.
- Before submitting, verify the demo video and domain challenge in the portal.
  `mcp.json` names the public authorization, token and registration endpoints
  for dynamic client registration. Verify these and the callback URLs before
  publishing. Never include credentials, access tokens or private keys.

## Checks

Run `python3 tests/test_package.py` for the offline checks. They are not a
live sign-in test or a directory approval. See the
[release checklist](RELEASE-CHECKLIST.md) and
[review test cases](TEST-CASES.md) before submitting.

## Rules

- Keep both copyright notices in `LICENSE`; the offline checks look for them.
- Never commit service keys, reviewer credentials or real customer data.
- One skills tree: no platform-specific copies of a skill.


## MCP Registry

`server.json` is the customer connector's entry in the official MCP Registry
(`com.answeringservicecare/client-portal`). The public research server
(`com.answeringservicecare/public`) is published separately, and the offline
checks fail if this file ever names it. When the connector address, title or
description changes, raise the `version`, merge to `main`, then run **Publish
Answering Service Care to the MCP Registry** from the Actions tab.

The workflow signs in with the answeringservicecare.com domain key: the
`v=MCPv1` TXT record on answeringservicecare.com holds the public key, and the
repository secret `MCP_REGISTRY_PRIVATE_KEY` holds the private key as hex.
Never commit the key. If it is lost, generate a new pair, replace the TXT
record, and update the secret.

The entry was first published on December 16, 2026 as
`io.github.Answering-Service-Care/client-portal`, before the domain key was
available. Retire it, or any other old `io.github.Answering-Service-Care` entry, with
**Retire an old MCP Registry entry** from the Actions tab. That workflow signs in
with GitHub's own identity token, which is what published the old entry; a
personal `mcp-publisher login github` gets a 403 for org entries.

## Releasing

1. Raise the version in all three manifests: `plugins/answering-service-care/.claude-plugin/plugin.json`,
   `.claude-plugin/marketplace.json` and `plugin.json`. **Validate customer plugin package**
   fails a pull request when they disagree (`scripts/check_release.py`). Raise
   `server.json`'s own `version` only when the registry entry changes.
2. Merge to `main`. The Claude directory picks up `main` on its own.
3. Tag the merge commit `v<version>` (for example `v1.3.9`) and push the tag. The
   **Release** workflow checks that the tag matches, builds the ChatGPT upload ZIP,
   attaches it to a draft GitHub release, and checks `server.json` against the MCP
   Registry without publishing. Pull requests that change the package run the same
   workflow and keep the ZIP as a downloadable artifact.
4. Upload the ZIP by hand in the ChatGPT developer portal (**With MCP**).
5. If the release workflow says the `server.json` version isn't in the registry yet,
   run **Publish Answering Service Care to the MCP Registry**. It waits for a reviewer
   on the `mcp-registry` environment before it signs in and publishes.

## Gemini CLI

`gemini-extension.json` and `GEMINI.md` at the repository root make this
repository a Gemini CLI extension. Gemini CLI doesn't load the plugin's skills,
so the extension is read-only: `includeTools` lists only tools that
`docs/TOOLS.md` classes as Read (no billing tool), and the offline checks fail
if a write tool is added. Keep its `version` equal to `plugin.json`'s.

To appear in the Gemini CLI extensions gallery, a maintainer adds the
`gemini-cli-extension` topic to the repository and publishes a GitHub release
(for example `v1.3.9`). The gallery picks it up within a day or two. Later
releases update it.
