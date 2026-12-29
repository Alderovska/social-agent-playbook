#!/usr/bin/env python3
"""
Test of the linkedin-organic MCP server against the real LinkedIn API.
Talks to server.py over stdio exactly like Claude does.

IMPORTANT, unlike the Meta connector's selftest: LinkedIn's Posts API has no
unpublished/draft state. The non-reads-only test creates a REAL, PUBLIC post
(clearly marked "selftest, deleting shortly") and deletes it right after, but
it IS visible to your network for the few seconds in between. Run it only
when you are fine with that, and prefer --reads-only otherwise.

Tokens are never printed (the server never returns them).

Usage:
  LINKEDIN_TOKENS_FILE=~/.config/<you>/linkedin-tokens.env python3 selftest.py [--account KEY] [--reads-only]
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

ok, who = call("linkedin_whoami"); show("whoami", ok, who)
ok, d = call("linkedin_check_connection"); show("check_connection", ok, d, 400)

ok, d = call("linkedin_create_post", commentary="selftest dry run")
show("create DRY RUN (no confirm)", ok and d.get("dry_run") is True, d, 300)

if READS_ONLY:
    print("\nreads only. passed %d, failed %d" % (ok_count[0], fail_count[0]))
    sys.exit(1 if fail_count[0] else 0)

print("\nAbout to create a REAL, PUBLIC post for a few seconds, then delete it.")
ok, d = call("linkedin_create_post",
             commentary="selftest: тестовий пост linkedin-organic, видаляється одразу.",
             confirm=True)
show("create PUBLISHED", ok and d.get("id"), d, 300)
post_id = d.get("id") if ok else None

if post_id:
    ok, g = call("linkedin_get_post", id=post_id)
    show("get after create", ok, g, 300)
    ok, x = call("linkedin_delete_post", id=post_id)
    show("delete DRY RUN", ok and x.get("dry_run") is True, x, 300)
    ok, x = call("linkedin_delete_post", id=post_id, confirm=True)
    show("delete", ok, x)
    ok, g = call("linkedin_get_post", id=post_id)
    show("deleted (expect error)", not ok, g, 200)
else:
    print("SKIP delete checks: no post id returned (see error above).")

print("\npassed %d, failed %d" % (ok_count[0], fail_count[0]))
proc.stdin.close()
proc.wait(timeout=5)
sys.exit(1 if fail_count[0] else 0)
