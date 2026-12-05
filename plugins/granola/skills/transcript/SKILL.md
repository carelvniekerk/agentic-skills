---
name: transcript
description: Find one meeting in Granola and return its transcript, AI summary, the user's private notes and its attendees through the bundled Granola MCP server. Make sure to use this skill whenever the user asks for, writes or files anything built on a meeting that Granola may hold, such as meeting notes, minutes, a summary, action items, a follow-up email, a client debrief, a call report or a note for the knowledge base, says "my call with", "the workshop this morning", "yesterday's meeting", "get the transcript" or "what did we agree", or when another skill needs the record of a meeting, even if they never say Granola. Not for scheduling or calendar questions, a blank notes template with no specific meeting, or notes the user has pasted or points to as a file.
argument-hint: "[day, title or client]"
allowed-tools: mcp__plugin_granola_granola__list_meetings mcp__plugin_granola_granola__get_meetings mcp__plugin_granola_granola__get_meeting_transcript mcp__plugin_granola_granola__list_meeting_folders mcp__plugin_granola_granola__get_account_info mcp__claude_ai_Granola__list_meetings mcp__claude_ai_Granola__get_meetings mcp__claude_ai_Granola__get_meeting_transcript mcp__claude_ai_Granola__list_meeting_folders mcp__claude_ai_Granola__get_account_info
---

# Granola transcript

Fetches the record of one meeting from Granola and returns it in the fixed block under "Output".
It writes no file, saves nothing to memory and does no filing, so the task that called it decides what happens to the meeting, including any duplicate check on `granola_id`.
The calling task is whatever the user asked for, such as minutes, a follow-up email or a knowledge-base note.

## Contents

- Workflow
- Output
- Speaker labels
- Gotchas
- Strict prohibitions

## Workflow

Use the tools of whichever Granola server is connected, either the plugin's (`mcp__plugin_granola_granola__`) or the claude.ai connector (`mcp__claude_ai_Granola__`).
Refer to the tools by the unqualified names below and read each tool's parameters from its schema, because the server defines them and they may change.
If neither server is connected, tell the user to run `/mcp` and authenticate `granola`, then stop.

```text
Transcript progress:
- [ ] 1. Pin down the meeting (day, title words, client, attendees)
- [ ] 2. Get the user's display name with get_account_info
- [ ] 3. Find candidates with list_meetings
- [ ] 4. Show a numbered list and wait for the user's choice
- [ ] 5. Fetch summary, notes and attendees with get_meetings
- [ ] 6. Fetch the transcript with get_meeting_transcript
- [ ] 7. Relabel speakers
- [ ] 8. Return the block and stop
```

1. Take the day, title words, client and attendees from the user's request or from the calling task.
If none of them narrows the search, list the most recent meetings instead of asking for details.
2. Call `get_account_info` now and keep the display name for step 7.
It runs before the pause for the user's pick on purpose, because the `allowed-tools` grant clears at the next message and the calls after the pick may ask for permission.
3. Call `list_meetings` for that day and filter locally by title, client and attendee.
Call `list_meeting_folders` only when the user names a folder.
If nothing matches, widen the window by one day on each side once.
If that finds nothing either, report that Granola holds no matching meeting and stop.
Do not pick the nearest meeting.
4. Always show a numbered list, even for a single match, with title, start time (`YYYY-MM-DD HH:MM`, 24-hour) and attendees.
Wait for the number, because the user wants to confirm every transcript that enters the conversation.
5. Call `get_meetings` for the chosen meeting to get the AI summary, the private notes and the attendee metadata.
6. Call `get_meeting_transcript`.
It needs a paid Granola plan.
If the call fails or returns nothing, set `transcript_status` to `unavailable` or `empty`, quote the tool's error text, and continue with the summary and notes.
Never rebuild a transcript from the summary.
7. Apply the speaker rules below to the transcript.
8. Return the block and nothing else, then stop.
Do not summarise the transcript, and do not cut it short.

## Output

````text
granola_id: <id from Granola>
title: <title>
start: <YYYY-MM-DD HH:MM>
attendees: <name (email when given)>, ...
transcript_status: complete | unavailable (<tool error>) | empty

## Summary
<Granola AI summary, or "none recorded">

## Notes
<the user's private notes, or "none recorded">

## Transcript
<verbatim transcript with relabelled speakers, or "not available">
````

Copy attendee names and emails as Granola gives them, and leave a field out of the attendee line when Granola has no value for it.

## Speaker labels

Granola labels speakers `Me` and `Them`.
Write the display name from `get_account_info` (step 2) in place of `Me`.
Replace `Them` with the other attendee's name only when the attendee list shows exactly two people in total, the user and one other.
If the list has three or more people, or does not show whether it includes the user, leave `Them` as it is.
Leave any speaker label that is already a name unchanged.

## Gotchas

- The transcript tool needs a paid plan, so a failure there is usually the plan and not a fault in the call.
The summary and notes still come back.
- The `mcp__claude_ai_Meetings__*` tools are a different connector.
Do not use them for this skill.
- A server bundled in a plugin replaces a claude.ai connector on the same endpoint, so only one of the two prefixes will be connected.
- The five tool names above were taken from an earlier version of this integration and not re-checked against the live server.
If one is missing, say which, carry on with the others and report what could not be fetched.
- A transcript holds speech from people who did not agree to this use.
Never write it, or a passage of it, to auto memory, `MEMORY.md` or a note, and mention DSGVO to the user when the meeting was with a client or an external party and they have not raised it themselves.

## Strict prohibitions

| Prohibited | Reason |
| --- | --- |
| Choosing a meeting without the user's number | The list is the confirmation, and a wrong meeting puts another client's speech into the task |
| Fetching the transcript of more than one meeting unless the user asks for several | Each transcript is client speech sent to a hosted service |
| Calling any Granola tool that creates, edits, shares or deletes | This skill reads only |
| Writing the transcript to a file, to memory or to a note | Filing belongs to the calling task, and memory must never hold client speech |
| Inventing a transcript, speaker name or attendee that Granola did not return | The calling task treats the block as the record |
| Adding an `Authorization` header to the plugin's `.mcp.json` | A header the server rejects stops the OAuth flow, so the connection fails |
