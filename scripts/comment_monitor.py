"""LAPRO Instagram comment -> reply + DM lead monitor.

Modes
  seed                          mark every existing comment as already handled (run once before enabling)
  scan                          read-only: list new comments and which rule would match. Changes nothing.
  review                        read-only: list comments waiting for a human (no rule matched)
  auto [--dry-run]              handle new comments: matched rule -> public reply + DM; no match -> left for a human
  send <comment_id> [--reply] [--dm] [--rule NAME]
                                handle one comment by hand (e.g. after review)

Rules live in content/metrics/auto_responses.json:
  [{"name", "match_text", "match_media_id"?, "reply", "dm"}]   first match wins.
  - match_text: word(s) matched case-insensitively as a whole word/phrase in the comment.
  - public replies may NEVER contain links (checked at load time). Links go in DMs only.
  - a DM containing "{{" (an unfilled placeholder) is refused.

Secrets (environment only; never printed, logged or committed):
  COMPOSIO_API_KEY, IG_BUSINESS_ACCOUNT_ID, CONNECTED_ACCOUNT_ID, USER_ID, IG_HANDLE
Without COMPOSIO_API_KEY the script falls back to the local, logged-in `composio` CLI
(handy for testing on your own machine). IG_BUSINESS_ACCOUNT_ID/IG_HANDLE are then looked up.

State: content/metrics/comment_state.json (which comments were seen / handled).
Safety:
  - with no seeded state, `auto` (and `scan` in CI) seeds first and answers nothing, so old comments are never answered.
  - comments older than the seed time, from our own account, or replies in a thread are skipped.
  - before replying we check the thread for an existing reply from our account (no double replies).
  - LAPRO users can be 13-17: DMs carry only the promised resource.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES_FILE = ROOT / "content" / "metrics" / "auto_responses.json"
STATE_FILE = ROOT / "content" / "metrics" / "comment_state.json"
API = "https://backend.composio.dev/api/v3.1/tools/execute"
MEDIA_LOOKBACK = int(os.environ.get("MEDIA_LOOKBACK", "25"))  # how many recent posts to watch
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # emoji in comments on Windows consoles
URL_RE = re.compile(r"(https?://|www\.|\b[a-z0-9-]+\.(com|fit|app|io|co|net|org|me|link|ly)\b)", re.I)


# ---------------------------------------------------------------- Composio access
class Composio:
    """Runs Composio tools via REST (CI) or the local CLI (dev). Never prints secrets."""

    def __init__(self) -> None:
        self.key = os.environ.get("COMPOSIO_API_KEY")
        self.account = os.environ.get("CONNECTED_ACCOUNT_ID")
        self.user = os.environ.get("USER_ID")
        self.cli = None
        if not self.key:
            exe = shutil.which("composio") or str(Path.home() / ".composio" / ("composio.exe" if os.name == "nt" else "composio"))
            if not Path(exe).exists():
                sys.exit("No COMPOSIO_API_KEY and no local composio CLI found.")
            self.cli = exe

    def _post(self, url: str, body: dict) -> dict:
        req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                     headers={"Content-Type": "application/json", "x-api-key": self.key})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:  # body may echo request ids, never our key
            return {"successful": False, "error": f"HTTP {e.code}: {e.read()[:500].decode(errors='replace')}"}

    def tool(self, slug: str, args: dict) -> dict:
        if self.cli:
            p = subprocess.run([self.cli, "execute", slug, "-d", json.dumps(args)], capture_output=True, text=True, encoding="utf-8")
            try:
                return json.loads(p.stdout)
            except json.JSONDecodeError:
                return {"successful": False, "error": (p.stderr or p.stdout)[:500]}
        body = {"arguments": args}
        if self.account:
            body["connected_account_id"] = self.account
        if self.user:
            body["user_id"] = self.user
        return self._post(f"{API}/{slug}", body)

    def proxy_post(self, endpoint: str, payload: dict) -> dict:
        if self.cli:
            p = subprocess.run([self.cli, "proxy", endpoint, "-t", "instagram", "-X", "POST",
                                "-H", "content-type: application/json", "-d", json.dumps(payload)],
                               capture_output=True, text=True, encoding="utf-8")
            try:
                out = json.loads(p.stdout)
            except json.JSONDecodeError:
                return {"successful": False, "error": (p.stderr or p.stdout)[:500]}
            ok = p.returncode == 0 and not (isinstance(out, dict) and out.get("error"))
            return {"successful": ok, "data": out, "error": None if ok else out}
        body = {"endpoint": endpoint, "method": "POST", "body": payload}
        if self.account:
            body["connected_account_id"] = self.account
        if self.user:
            body["user_id"] = self.user
        out = self._post(f"{API}/proxy", body)
        status = out.get("status") or out.get("data", {}).get("status")
        ok = out.get("successful", True) and not out.get("error") and (status is None or int(status) < 400)
        return {"successful": ok, "data": out, "error": None if ok else out}


def unwrap(resp: dict) -> dict:
    """Composio often nests Graph responses as data.data; return the innermost dict holding 'data'."""
    d = resp.get("data") or {}
    while isinstance(d, dict) and isinstance(d.get("data"), dict):
        d = d["data"]
    return d if isinstance(d, dict) else {}


def items(resp: dict) -> list:
    d = resp.get("data") or {}
    for _ in range(3):
        if isinstance(d, dict) and isinstance(d.get("data"), list):
            return d["data"]
        d = d.get("data") if isinstance(d, dict) else None
    return []


def cursor(resp: dict) -> str | None:
    d = resp.get("data") or {}
    for _ in range(3):
        if isinstance(d, dict) and "paging" in d:
            return (d["paging"].get("cursors") or {}).get("after") if d["paging"].get("next") else None
        d = d.get("data") if isinstance(d, dict) else None
    return None


# ---------------------------------------------------------------- rules + state
def load_rules() -> list[dict]:
    rules = json.loads(RULES_FILE.read_text(encoding="utf-8"))
    for r in rules:
        for k in ("name", "match_text", "reply", "dm"):
            if not r.get(k):
                sys.exit(f"rule {r.get('name')!r} is missing {k!r}")
        if URL_RE.search(r["reply"]):
            sys.exit(f"rule {r['name']!r}: public reply contains a link. Links go in the DM only.")
        if len(r["reply"]) > 300:
            sys.exit(f"rule {r['name']!r}: reply longer than Instagram's 300 characters")
    return rules


def match_rule(rules: list[dict], text: str, media_id: str) -> dict | None:
    for r in rules:
        if r.get("match_media_id") and r["match_media_id"] != media_id:
            continue
        if re.search(rf"(?<!\w){re.escape(r['match_text'].strip())}(?!\w)", text or "", re.I):
            return r
    return None


def load_state() -> dict | None:
    return json.loads(STATE_FILE.read_text(encoding="utf-8")) if STATE_FILE.exists() else None


def save_state(state: dict) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=1, sort_keys=True), encoding="utf-8")


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def parse_ts(s: str) -> dt.datetime:
    # Instagram gives "2026-12-01T12:00:00+0000"; our state uses "+00:00". Accept both.
    s = s.replace("Z", "+00:00")
    s = re.sub(r"([+-]\d{2})(\d{2})$", r"\1:\2", s)
    return dt.datetime.fromisoformat(s)


# ---------------------------------------------------------------- Instagram reads
def account(c: Composio) -> tuple[str, str]:
    ig_id, handle = os.environ.get("IG_BUSINESS_ACCOUNT_ID"), os.environ.get("IG_HANDLE")
    if not (ig_id and handle):
        info = unwrap(c.tool("INSTAGRAM_GET_USER_INFO", {}))
        ig_id, handle = ig_id or info.get("id"), handle or info.get("username")
    if not ig_id:
        sys.exit("Could not determine the Instagram business account id.")
    return ig_id, (handle or "").lstrip("@").lower()


def recent_media(c: Composio, ig_id: str) -> list[dict]:
    r = c.tool("INSTAGRAM_GET_IG_USER_MEDIA", {"ig_user_id": ig_id, "limit": MEDIA_LOOKBACK,
                                               "fields": "id,caption,timestamp,permalink,comments_count"})
    if not r.get("successful", True) or r.get("error"):
        sys.exit(f"media fetch failed: {str(r.get('error'))[:300]}")
    return items(r)


def comments(c: Composio, media_id: str) -> list[dict]:
    out, after = [], None
    for _ in range(20):  # max 2000 comments per post per run
        args = {"ig_media_id": media_id, "limit": 100, "fields": "id,text,username,timestamp,parent_id,from"}
        if after:
            args["after"] = after
        r = c.tool("INSTAGRAM_GET_IG_MEDIA_COMMENTS", args)
        if r.get("error"):
            print(f"  ! comments for {media_id} failed: {str(r['error'])[:200]}")
            break
        out += items(r)
        after = cursor(r)
        if not after:
            break
    for cm in out:
        cm["media_id"] = media_id
        cm["username"] = cm.get("username") or (cm.get("from") or {}).get("username")
    return out


def all_comments(c: Composio, ig_id: str) -> list[dict]:
    res = []
    for m in recent_media(c, ig_id):
        res += comments(c, m["id"])
    return res


def already_replied(c: Composio, comment_id: str, handle: str) -> bool:
    r = c.tool("INSTAGRAM_GET_IG_COMMENT_REPLIES", {"ig_comment_id": comment_id, "fields": "id,username"})
    return any((x.get("username") or "").lower() == handle for x in items(r))


# ---------------------------------------------------------------- actions
def do_reply(c: Composio, comment_id: str, text: str) -> dict:
    assert not URL_RE.search(text), "public replies must not contain links"
    return c.tool("INSTAGRAM_POST_IG_COMMENT_REPLIES", {"ig_comment_id": comment_id, "message": text})


def do_dm(c: Composio, ig_id: str, comment_id: str, text: str) -> dict:
    if "{{" in text:
        return {"successful": False, "error": "DM still has an unfilled {{placeholder}}; not sent"}
    # Instagram "private reply": a DM addressed to the comment, allowed within 7 days of the comment.
    return c.proxy_post(f"/{ig_id}/messages", {"recipient": {"comment_id": comment_id}, "message": {"text": text}})


def new_comments(state: dict, cms: list[dict], handle: str) -> list[dict]:
    seeded = parse_ts(state["seeded_at"])
    out = []
    for cm in cms:
        if cm["id"] in state["seen"]:
            continue
        if cm.get("parent_id"):  # replies inside a thread are not leads
            continue
        if (cm.get("username") or "").lower() == handle:
            continue
        if cm.get("timestamp") and parse_ts(cm["timestamp"]) <= seeded:
            continue
        out.append(cm)
    return out


def show(cm: dict, rule: dict | None) -> str:
    who = cm.get("username", "?")
    txt = (cm.get("text") or "").replace("\n", " ")[:80]
    return f"{cm['id']}  @{who}: {txt!r}  ->  {rule['name'] if rule else 'NEEDS HUMAN'}"


# ---------------------------------------------------------------- modes
def cmd_seed(c, ig_id, handle):
    cms = all_comments(c, ig_id)
    state = load_state() or {"seen": {}}
    state["seeded_at"] = now()
    for cm in cms:
        state["seen"].setdefault(cm["id"], {"status": "seeded", "at": state["seeded_at"]})
    save_state(state)
    print(f"seeded {len(cms)} existing comments; only comments after {state['seeded_at']} will be handled")


def need_state() -> dict:
    st = load_state()
    if not st or "seeded_at" not in st:
        sys.exit("No seeded state. Run `seed` first so old comments are skipped.")
    return st


def cmd_scan(c, ig_id, handle, rules):
    if os.environ.get("GITHUB_ACTIONS") == "true" and not (load_state() or {}).get("seeded_at"):
        print("no seeded state in CI: seeding now so old comments are never answered")
        cmd_seed(c, ig_id, handle)
        return
    st = load_state() or {"seen": {}, "seeded_at": "1970-01-01T00:00:00+00:00"}
    if "seeded_at" not in st:
        st["seeded_at"] = "1970-01-01T00:00:00+00:00"
    cms = all_comments(c, ig_id)
    fresh = new_comments(st, cms, handle)
    print(f"{len(cms)} comments on {MEDIA_LOOKBACK} recent posts; {len(fresh)} new{' (not seeded yet: all count as new)' if not load_state() else ''}")
    for cm in fresh:
        print("  " + show(cm, match_rule(rules, cm.get("text", ""), cm["media_id"])))


def cmd_review(c, ig_id, handle, rules):
    st = load_state() or {"seen": {}}
    pending = {k: v for k, v in st.get("seen", {}).items() if v.get("status") == "needs_human"}
    print(f"{len(pending)} comment(s) waiting for a human:")
    for cid, v in pending.items():
        print(f"  {cid}  @{v.get('username')}: {v.get('text', '')[:80]!r}  (media {v.get('media_id')}, {v.get('at')})")
    if st.get("seeded_at"):
        fresh = [cm for cm in new_comments(st, all_comments(c, ig_id), handle) if not match_rule(rules, cm.get("text", ""), cm["media_id"])]
        if fresh:
            print(f"{len(fresh)} new unmatched comment(s) not yet recorded:")
            for cm in fresh:
                print("  " + show(cm, None))
    print("Handle one with: python scripts/comment_monitor.py send <comment_id> --reply --dm --rule <name>")


def cmd_auto(c, ig_id, handle, rules, dry):
    if not (load_state() or {}).get("seeded_at"):
        # First run (or the Actions cache was lost): seed instead of answering old comments.
        print("no seeded state yet: seeding now; replies start from the next run")
        if not dry:
            cmd_seed(c, ig_id, handle)
        return
    st = need_state()
    fresh = new_comments(st, all_comments(c, ig_id), handle)
    print(f"{len(fresh)} new comment(s){' [dry run]' if dry else ''}")
    for cm in fresh:
        rule = match_rule(rules, cm.get("text", ""), cm["media_id"])
        print("  " + show(cm, rule))
        rec = {"at": now(), "username": cm.get("username"), "text": (cm.get("text") or "")[:200], "media_id": cm["media_id"]}
        if not rule:
            if not dry:
                st["seen"][cm["id"]] = rec | {"status": "needs_human"}
            continue
        if dry:
            print(f"     would reply: {rule['reply']!r}\n     would DM:    {rule['dm'][:80]!r}")
            continue
        if already_replied(c, cm["id"], handle):
            st["seen"][cm["id"]] = rec | {"status": "already_replied", "rule": rule["name"]}
            continue
        r1 = do_reply(c, cm["id"], rule["reply"])
        r2 = do_dm(c, ig_id, cm["id"], rule["dm"])
        ok1, ok2 = not r1.get("error"), r2.get("successful") and not r2.get("error")
        print(f"     reply {'ok' if ok1 else 'FAILED'} · dm {'ok' if ok2 else 'FAILED'}")
        st["seen"][cm["id"]] = rec | {"status": "done" if ok1 and ok2 else "partial", "rule": rule["name"],
                                      "reply_ok": ok1, "dm_ok": bool(ok2),
                                      "error": None if ok1 and ok2 else str(r1.get("error") or r2.get("error"))[:300]}
        save_state(st)  # save after each so a crash never double-sends
    if not dry:
        save_state(st)


def cmd_send(c, ig_id, handle, rules, cid, reply, dm, rule_name):
    if not (reply or dm):
        sys.exit("say what to send: --reply and/or --dm")
    st = load_state() or {"seen": {}}
    rec = st["seen"].get(cid, {})
    rule = next((r for r in rules if r["name"] == rule_name), None) if rule_name else match_rule(rules, rec.get("text", ""), rec.get("media_id", ""))
    if not rule:
        sys.exit("No rule matched this comment; pass --rule <name> (see content/metrics/auto_responses.json).")
    if reply:
        if already_replied(c, cid, handle):
            print("already replied in this thread; skipping public reply")
        else:
            r = do_reply(c, cid, rule["reply"])
            print("reply", "ok" if not r.get("error") else f"FAILED: {str(r['error'])[:200]}")
    if dm:
        r = do_dm(c, ig_id, cid, rule["dm"])
        print("dm", "ok" if r.get("successful") and not r.get("error") else f"FAILED: {str(r.get('error'))[:200]}")
    st["seen"][cid] = rec | {"status": "sent_by_hand", "rule": rule["name"], "at": now()}
    save_state(st)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="mode", required=True)
    sub.add_parser("seed")
    sub.add_parser("scan")
    sub.add_parser("review")
    a = sub.add_parser("auto")
    a.add_argument("--dry-run", action="store_true")
    s = sub.add_parser("send")
    s.add_argument("comment_id")
    s.add_argument("--reply", action="store_true")
    s.add_argument("--dm", action="store_true")
    s.add_argument("--rule")
    args = p.parse_args()

    rules = load_rules()
    c = Composio()
    ig_id, handle = account(c)
    if args.mode == "seed":
        cmd_seed(c, ig_id, handle)
    elif args.mode == "scan":
        cmd_scan(c, ig_id, handle, rules)
    elif args.mode == "review":
        cmd_review(c, ig_id, handle, rules)
    elif args.mode == "auto":
        cmd_auto(c, ig_id, handle, rules, args.dry_run)
    elif args.mode == "send":
        cmd_send(c, ig_id, handle, rules, args.comment_id, args.reply, args.dm, args.rule)


if __name__ == "__main__":
    main()
