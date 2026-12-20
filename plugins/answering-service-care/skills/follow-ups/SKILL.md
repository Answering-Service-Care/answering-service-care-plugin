---
name: follow-ups
description: Review, schedule, cancel or troubleshoot follow-up To Dos for texts, emails and human callbacks, and place one user-approved AI call at a time on eligible accounts. Each AI call opens by saying an AI is calling for the user. Use for open reminders, callback requests and missed follow-ups.
---

# Follow-ups and callbacks

A To Do can contact a real person immediately or on a schedule. A request
to draft, preview or test something never authorizes a send.

An AI call is different from a text, email or human callback. It is always
one call, to one number, that the user asks for or approves by itself. It
runs right away or once at a set time later today, never on a repeating
schedule, never from a list, spreadsheet or campaign, and never without the
user approving that call. Each AI call opens by saying that an AI is calling
for the user's business.

## What's open

Use `list_to_dos` on the requested account and line. Follow pagination
until the requested range is covered. Report the recipient, delivery type,
next send and time zone. Limit personal details to what the user needs.

## Add one

1. Verify the account and line using `get_account`. Check `list_to_dos` for
   duplicates. If the user says "call" without specifying who should place
   it, ask whether they want a person or an AI assistant. Never switch
   between them without a new decision and confirmation. If the user asks
   for AI calls to several numbers, on a repeating schedule, from a list or
   as a campaign, say that through this plugin AI calls are placed one at a
   time with their approval for each, and offer a human callback or a text
   instead.
2. Confirm the recipient and the channel details below. Use only verified
   sending numbers, addresses and assistants on this account.
3. Confirm the schedule and time zone. The options are now, set times today
   or a repeating schedule. An AI call takes only now or one set time
   today. A single future date is unsupported. Never turn it into a
   recurring reminder. For weekly schedules specify weekdays. For
   monthly schedules specify the dates or the week and weekday, such as
   "second Tuesday". A bare weekday means every such weekday. Confirm the
   interval and first send, including for a schedule like every six months.
4. Show the line, sender, recipient and full destination, delivery type,
   exact message or call purpose, schedule, first send, time zone and usage
   costs. Include the human instructions or the AI assistant and approved
   variables. For an AI call, also say that it opens by saying an AI is
   calling for the business. Get explicit approval before each `create_to_do`
   call, even for a list of texts or emails. If anything changes, show the
   revision and ask again.
5. Submit once. Check the response and `list_to_dos`. Convert any returned
   UTC next occurrence to the confirmed time zone. Report exactly what was
   saved or queued. A saved To Do does not prove delivery. If the result
   is unclear, check the records before any retry to avoid duplicate sends.

## Choose the delivery type

- **Text** (`sms`) uses the account's texting number in `from`, the
  recipient in `contact` and the exact text in `message_text`.
- **Email** (`email`) needs an authorized full `from_email` address, the
  recipient in `contact`, a subject and `message_text`. Preserve the user's
  wording and links. If a sender is refused, ask for a valid one.
- **Human callback** (`call`) puts the number to dial and what the person
  should do in `instructions`. For a related message use its short code
  and include only details needed to place the call.
- **AI callback** (`ai_outbound_call`) requires an enabled account and a
  configured assistant. It is one call to one phone number in `contact`,
  now or once at a set time today, with the user's approval for that call.
  Never give it a repeating schedule, never add AI calls from a list and
  never place one the user hasn't approved by itself. The call opens by
  saying that an AI is calling for the user's business. Only use an
  assistant whose opening says this. If you can't confirm that it does,
  don't place the call: offer a human callback, and say the account manager
  can update the assistant's opening. The assistant follows its configured
  prompt. Omit `instructions`. Use only approved
  snake_case `variables` supported by that prompt. Omit `ai_assistant_id`
  for the line's default. Only override it with a verified remote assistant
  ID for this account. If a requested assistant or feature is unavailable,
  stop and explain. Never guess an ID, enable a feature or change the prompt.

Every run counts toward usage. AI calls also use AI minutes. Explain any
requested answering machine detection charges and confirm whether to leave
a message or hang up. Never enable extra options by default. An AI billing
reminder is one AI call like any other, approved by itself. For it, use
`billing_reference` only on an eligible collector
account with a verified reference for an existing balance. Never invent a
reference, put it in `variables` or collect payment details in chat.

Never use a To Do to test delivery. See `message-triage` for test messages.

## Close or change one

There's no "done" status here: closing a To Do deletes it. `delete_to_do` cancels
everything it would still send. Show the recipient, content and schedule
and confirm each deletion separately. Check `list_to_dos` after deleting.

To change a To Do, explain that a replacement and a deletion are separate
actions. Check for overlapping sends, get approval for the replacement,
verify it, then ask separately before deleting the old one. If a step fails
or the next send is too close, stop and report what is still scheduled.

## Why a follow-up or callback didn't happen

1. **Find it.**
   - A To Do: `list_to_dos`. If it isn't listed, report the search scope and avoid guessing why.
   - A callback on a message: `search_messages` or `list_messages`. Don't open it with
     `get_message`: that marks it read and changes the record you're looking into.
2. **Check the To Do's setup** against what the user expected:
   - the days and times, in the account's time zone; a weekly or monthly To Do without
     the right days, or a one-time send whose time had already passed. A monthly To Do
     meant for one week of the month (the second Tuesday) that goes out every week, or
     on Sundays, was saved without its week: replace it;
   - the recipient's number or email, digit by digit;
   - how it was sent: texts stop reaching someone who replied STOP, until they text
     START to that number; an email can bounce or land in a spam or filtered folder.
3. **Read the message's history.** `list_message_activities` shows each delivery, read,
   pickup and status change. `list_message_notes` shows what Answering Service Care
   or your team noted, such as a callback attempt. Lay it out as a timeline in the
   line's time zone.
4. **Report** what the records show, then the likely cause, kept apart.

These tools don't show each send of a To Do. If the To Do is set up right and the records
don't explain what happened, your account manager can check the send. Don't create test
To Dos to find out: they reach real people.

Follow the separate approvals above to replace a To Do. If an on-call person's number or
email is wrong, use `contact-delivery`.

## Who can do this

The connector enforces what this login may do. If adding or deleting a To Do is refused,
say what was refused and that the account owner or your account manager can help; never
try another way.
