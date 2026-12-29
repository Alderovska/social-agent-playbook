#!/usr/bin/env python3
"""
Safe end-to-end test of the meta-organic MCP server against the real Meta API.
Talks to server.py over stdio exactly like Claude does.

Nothing becomes publicly visible:
  - Facebook: creates an UNPUBLISHED post, checks it, deletes it.
  - Instagram: creates a container only (never published, expires in 24 h).
  - Comments: dry-run reply only (no confirm).
Tokens are never printed (the server never returns them).

Usage:
  META_TOKENS_FILE=~/.config/<client>/meta-tokens.env python3 selftest.py [--account KEY] [--reads-only]
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]
ACCOUNT = args[args.index("--account") + 1] if "--account" in args else None
READS_ONLY = "--reads-only" in args

proc = subprocess.Popen([sys.executable, os.path.join(HERE, "server.py")],
                        stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
_id = [0]
ok_count, fail_count = [0], [0]


def rpc(method, params=None):
    _id[0] += 1
    proc.stdin.write(json.dumps({"jsonrpc": "2.0", "id": _id[0], "method": method,
                                 "params": params or {}}) + "\n")
    proc.stdin.flush()
    return json.loads(proc.stdout.readline())


def call(name, **a):
    if ACCOUNT and "account" not in a:
        a["account"] = ACCOUNT
    r = rpc("tools/call", {"name": name, "arguments": a})["result"]
    text = r["content"][0]["text"]
    try:
        data = json.loads(text)
    except ValueError:
        data = text
    return (not r.get("isError")), data


def show(label, ok, data, maxlen=600):
    (ok_count if ok else fail_count)[0] += 1
    s = json.dumps(data, ensure_ascii=False) if not isinstance(data, str) else data
    print("%s %s: %s" % ("OK  " if ok else "FAIL", label, s[:maxlen]))


init = rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                          "clientInfo": {"name": "selftest", "version": "1"}})
print("server:", init["result"]["serverInfo"])
tools = [t["name"] for t in rpc("tools/list")["result"]["tools"]]
print("tools (%d): %s" % (len(tools), ", ".join(tools)))

ok, d = call("meta_list_accounts"); show("list_accounts", ok, d)
ok, d = call("meta_check_connection"); show("check_connection", ok, d)
ok, fb = call("meta_list_posts", platform="facebook", limit=3, include_scheduled=True)
show("fb posts", ok, fb)
ok, ig = call("meta_list_posts", platform="instagram", limit=3); show("ig media", ok, ig)
ok, d = call("meta_page_insights", date_preset="last_28d"); show("page insights", ok, d, 300)
ok, d = call("meta_ig_insights", days=28); show("ig insights", ok, d, 400)

ig_media = (ig.get("media") or []) if isinstance(ig, dict) else []
fb_posts = (fb.get("posts") or []) if isinstance(fb, dict) else []
if fb_posts:
    ok, d = call("meta_list_comments", platform="facebook", post_id=fb_posts[0]["id"], limit=5)
    show("fb comments", ok, d, 300)
    ok, d = call("meta_post_insights", platform="facebook", id=fb_posts[0]["id"]); show("fb post insights", ok, d, 300)
if ig_media:
    ok, d = call("meta_list_comments", platform="instagram", post_id=ig_media[0]["id"], limit=5)
    show("ig comments", ok, d, 300)
    comments = d.get("comments") if isinstance(d, dict) else None
    ok, d = call("meta_post_insights", platform="instagram", id=ig_media[0]["id"]); show("ig media insights", ok, d, 300)
    if comments:
        ok, d = call("meta_reply_comment", platform="instagram", comment_id=comments[0]["id"],
                     message="(test, not sent)")
        show("reply DRY RUN", ok and d.get("dry_run") is True, d, 300)

if READS_ONLY:
    print("\nreads only. passed %d, failed %d" % (ok_count[0], fail_count[0]))
    sys.exit(1 if fail_count[0] else 0)

# dry runs must not call Meta writes
ok, d = call("meta_fb_create_post", message="selftest dry run")
show("fb_create DRY RUN (no confirm)", ok and d.get("dry_run") is True, d, 300)

# unpublished FB post: create -> verify hidden -> delete -> verify gone
ok, d = call("meta_fb_create_post", message="meta-organic selftest (unpublished, deleted right away)",
             mode="unpublished", confirm=True)
show("fb_create UNPUBLISHED", ok, d, 300)
if ok and d.get("id"):
    pid = d["id"]
    ok, g = call("meta_get_object", id=pid, fields="id,message,is_published")
    show("unpublished check", ok and g.get("is_published") is False, g, 300)
    ok, x = call("meta_fb_delete", id=pid)
    show("fb_delete DRY RUN", ok and x.get("dry_run") is True, x, 300)
    ok, x = call("meta_fb_delete", id=pid, confirm=True); show("fb_delete", ok, x)
    ok, g = call("meta_get_object", id=pid, fields="id")
    show("deleted (expect error #10)", not ok, g, 200)

# IG: container only, never published
img = None
if ig_media:
    ok, m = call("meta_get_object", id=ig_media[0]["id"], fields="media_type,media_url")
    if ok and m.get("media_type") == "IMAGE":
        img = m.get("media_url")
if img:
    ok, c = call("meta_ig_publish", media_url=img, caption="selftest container, not published")
    show("ig CONTAINER only", ok and c.get("published") is False and c.get("status_code") == "FINISHED", c, 400)
else:
    print("SKIP ig container: latest IG media is not an IMAGE")

print("\npassed %d, failed %d" % (ok_count[0], fail_count[0]))
proc.stdin.close()
proc.wait(timeout=5)
sys.exit(1 if fail_count[0] else 0)
