# Directive: comment → reply + DM lead monitor

**Goal:** when someone comments a CTA keyword (e.g. TAPER) on @lapro.app, reply publicly (no links) and DM them the promised resource. Anything that doesn't match a rule waits for a human.

## Tools
- `scripts/comment_monitor.py`: modes `seed`, `scan`, `review`, `auto [--dry-run]`, `send <comment_id> --reply --dm [--rule NAME]`
- `content/metrics/auto_responses.json`: the rules (first match wins)
- `.github/workflows/lead-monitor.yml`: every 30 min (free-tier friendly). Runs `scan` (read-only) unless the repo variable `LEAD_AUTO` is `true`.

## Switching it on (in order)
1. The user creates a private GitHub repo for this folder and adds the secrets `COMPOSIO_API_KEY`, `IG_BUSINESS_ACCOUNT_ID`, `CONNECTED_ACCOUNT_ID`, `USER_ID` and `IG_HANDLE`. Never echo them, commit them, or put them in any frontend.
2. Fill every `{{PLACEHOLDER}}` in the DM texts with the real resource link. The script refuses to send a DM that still has one.
3. Seeding is automatic: the first CI run with no state seeds instead of scanning. You can also run it by hand with `mode=seed`.
4. Watch a few `scan` runs in the Actions log.
5. Only when the user says so: set the repo variable `LEAD_AUTO=true`.

## Rules for rules
- `reply`: no links (enforced), at most 300 characters, not all caps.
- `dm`: only the promised resource plus a short sign-off. LAPRO users can be 13–17, so no other marketing, no discount pushes and no asks for personal info.
- Add a rule before a post with that CTA keyword goes live.

## Local testing
Without `COMPOSIO_API_KEY`, the script uses the logged-in local `composio` CLI. `scan` and `review` are read-only. `auto` refuses to run until `seed` has been run.

## Learnings
- 2026-12-19: Instagram comment timestamps look like `+0000`; parse both that and ISO `+00:00`.
- 2026-12-19: The comment `username` can arrive only under `from.username`.
- 2026-12-19: Composio's `INSTAGRAM_SEND_TEXT_MESSAGE` needs a PSID, which a commenter doesn't have yet. DMs use Instagram's private reply (`POST /{ig_id}/messages` with `recipient.comment_id`) through Composio proxy. This only works within 7 days of the comment and needs the messaging permission on the connection. **Not yet tested live.**
- 2026-12-19: Windows consoles crash on emoji unless stdout is UTF-8 (the script reconfigures it).
