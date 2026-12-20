# Answering Service Care plugin for Claude

For Answering Service Care customers. Connect Claude to your account with your own
Client Portal login, then ask about your messages, To Dos and who's on call, and make
the changes your login allows. Eligible accounts can also have their AI assistant make a
call for you. Through this plugin, AI calls are placed one at a time, each with your
approval, and every AI call begins by saying an AI is calling on your behalf.

Try asking: "What came in overnight that needs action?", "Who's on call tonight?" or
"Preview weekend coverage with maintenance first and the property manager as backup."

## What's included

- **The Answering Service Care connector** at
  `https://mcp.answeringservicecare.com/api/v2/mcp`. Sign in with your Client Portal
  login, and your two-step code if your login uses one.
- **Skills** that guide Claude through common jobs:

| Skill | What it does |
|---|---|
| `answering-service-care` | Picks the right skill for a request, and the order when a job needs several |
| `setup` | Connects your account and checks what your login can reach |
| `message-triage` | Reviews recorded urgency, callback deadlines and acknowledgment status, then helps with notes and updates |
| `follow-ups` | Schedules, reviews and cancels follow-up texts, emails and callbacks from our team, and checks on any that were missed. Places single AI calls you approve one at a time. Every AI call begins by saying an AI is calling on your behalf |
| `oncall-changes` | Previews coverage for any team, confirms individual shift changes, adds new shifts in batches and manages escalation levels |
| `contact-delivery` | Updates how on-call people are reached: numbers, texts, email |
| `message-delivery` | Traces a message that didn't arrive and finds the cause |
| `coverage-check` | Finds gaps in upcoming on-call coverage |
| `account-and-access` | Shows who has portal access, the contacts directory and the account's lines |
| `billing-handoff` | Shows your balance and the secure link to pay in the Client Portal |

## Install

In Claude Code, install the plugin from its marketplace:

```text
/plugin install answering-service-care --marketplace Answering-Service-Care/answering-service-care-plugin
```

For older Claude Code versions, add the marketplace first:

```text
/plugin marketplace add Answering-Service-Care/answering-service-care-plugin
/plugin install answering-service-care@answering-service-care
```

Then sign in with your Client Portal login when Claude asks.

## Your data and permissions

- Each person connects with their own login and gets the same access they have in
  the Client Portal. Approving a change in Claude never gives your login more access.
- Before a change, the skills show you exactly what will change and ask first.
- It never takes card or bank details in the chat. Payments happen only in the Client
  Portal.
- You can disconnect at any time from Claude's connector settings.
- See our [privacy policy](https://answeringservicecare.com/privacy-policy/) and
  [terms](https://answeringservicecare.com/terms-and-conditions/).

## Help

Setup guide: https://answeringservicecare.com/docs/ai/ask-asc-and-mcp/mcp/claude

Licensed under the MIT License.
