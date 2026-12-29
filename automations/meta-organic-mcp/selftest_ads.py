#!/usr/bin/env python3
"""
Safe test of the ads (Marketing API) tools of the meta-organic MCP server.
Reads accounts, campaigns and insights; with --write also creates ONE PAUSED test
campaign, reads it back and deletes it. Nothing is ever activated, nothing spends.

Usage:
  META_TOKENS_FILE=~/.config/<client>/meta-tokens.env python3 selftest_ads.py [--account act_123] [--write]
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]
ACCOUNT = args[args.index("--account") + 1] if "--account" in args else None
WRITE = "--write" in args
proc = subprocess.Popen([sys.executable, os.path.join(HERE, "server.py")],
                        stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
_id = [0]
res = {"ok": 0, "fail": 0}


def rpc(method, params=None):
    _id[0] += 1
    proc.stdin.write(json.dumps({"jsonrpc": "2.0", "id": _id[0], "method": method,
                                 "params": params or {}}) + "\n")
    proc.stdin.flush()
    return json.loads(proc.stdout.readline())


def call(label, tool_name, **a):
    r = rpc("tools/call", {"name": tool_name, "arguments": a})["result"]
    text = r["content"][0]["text"]
    ok = not r.get("isError")
    res["ok" if ok else "fail"] += 1
    print("%s %s: %s" % ("OK  " if ok else "FAIL", label, text.replace("\n", " ")[:500]))
    try:
        return ok, json.loads(text)
    except ValueError:
        return ok, text


rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                   "clientInfo": {"name": "selftest_ads", "version": "1"}})
ok, data = call("ad accounts", "meta_ads_list_accounts")
if not ok or not data.get("ad_accounts"):
    print("No ad accounts reachable. Check: ads token in the tokens file, system user assigned "
          "to the ad account, app has the Marketing API use case.")
    sys.exit(1)
acct = ACCOUNT or data["ad_accounts"][0]["id"]
print("Using ad account:", acct)
call("campaigns", "meta_ads_list", ad_account=acct, level="campaign", limit=5)
call("insights last 28d", "meta_ads_insights", ad_account=acct)
call("interest search", "meta_ads_search_targeting", ad_account=acct, q="yoga")
call("dry-run campaign", "meta_ads_create_campaign", ad_account=acct,
     name="TEST selftest (paused, delete me)", objective="OUTCOME_TRAFFIC")
if WRITE:
    ok, c = call("create PAUSED campaign", "meta_ads_create_campaign", ad_account=acct,
                 name="TEST selftest (paused, delete me)", objective="OUTCOME_TRAFFIC", confirm=True)
    if ok and isinstance(c, dict) and c.get("id"):
        call("read back", "meta_ads_get", ad_account=acct, id=c["id"],
             fields="id,name,status,effective_status")
        call("delete test campaign", "meta_ads_delete", ad_account=acct, id=c["id"], confirm=True)
print("\nRESULT: %d ok, %d failed" % (res["ok"], res["fail"]))
proc.stdin.close()
proc.wait()
