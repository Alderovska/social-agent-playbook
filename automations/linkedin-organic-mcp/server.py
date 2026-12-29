#!/usr/bin/env python3
"""
linkedin-organic MCP server (stdio). Thin wrapper over LinkedIn's REST API for
ORGANIC content on a PERSONAL profile ("Share on LinkedIn" product, Posts API).

Run:  LINKEDIN_TOKENS_FILE=~/.config/<person>/linkedin-tokens.env python3 server.py
No third-party dependencies (Python 3.9+). Logs go to stderr only and never
contain tokens.

Safety: every tool that writes is a DRY RUN unless confirm=true is passed.
UNLIKE the Meta connector, LinkedIn's Posts API has no draft/unpublished state
and no scheduling: there is no hidden preview to fall back on. Without
confirm=true, linkedin_create_post sends NOTHING to LinkedIn; it only shows
what would be sent. With confirm=true the post is PUBLISHED immediately.

STATUS: partly verified on one real account (12.2026). See
instructions-library/linkedin/ for setup and the known-limits module (62)
before relying on this for anything that matters.
"""
import json
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import linkedin_graph as lg  # noqa: E402

SERVER_NAME = "linkedin-organic"
SERVER_VERSION = "0.1.0"
PROTOCOL_VERSIONS = ["2025-06-18", "2025-03-26", "2024-11-05"]

IDN = None


def idn():
    global IDN
    if IDN is None:
        IDN = lg.Identities.load()
    return IDN


def log(msg):
    text = IDN.rest.scrub(msg) if IDN is not None else str(msg)
    sys.stderr.write("[linkedin-organic] %s\n" % text)
    sys.stderr.flush()


# ------------------------------------------------------------------ schema helpers

def S(type_, desc, **kw):
    d = {"type": type_, "description": desc}
    d.update(kw)
    return d


ACCOUNT = S("string", "Account key from linkedin_whoami/the tokens file (e.g. 'main'). "
                      "Optional when only one account or a default is configured.")
CONFIRM = S("boolean", "Must be true to actually call LinkedIn. Without it the tool only "
                       "shows what it would do (dry run) and sends nothing. Set true ONLY "
                       "after the user explicitly approved this exact action. LinkedIn has "
                       "no draft/unpublished state: confirm=true publishes immediately.",
            default=False)

RO = {"readOnlyHint": True, "openWorldHint": True}
WR = {"readOnlyHint": False, "destructiveHint": False, "openWorldHint": True}
DEL = {"readOnlyHint": False, "destructiveHint": True, "openWorldHint": True}

TOOLS = []
HANDLERS = {}


def tool(name, description, props, required=(), annotations=RO):
    def deco(fn):
        TOOLS.append({"name": name, "description": description,
                      "inputSchema": {"type": "object", "properties": props,
                                      "required": list(required),
                                      "additionalProperties": False},
                      "annotations": dict(annotations, title=name)})
        HANDLERS[name] = fn
        return fn
    return deco


def dry(action, details):
    return {"dry_run": True, "would_do": action, "details": details,
            "next_step": "Show this to the user. If they explicitly approve, call the same "
                         "tool again with the same arguments plus confirm=true. Remember: "
                         "LinkedIn publishes immediately, there is no hidden preview."}


# ------------------------------------------------------------------ read tools

@tool("linkedin_whoami",
      "Who this connector posts as: person URN, name (from LinkedIn's OpenID userinfo). "
      "Start here. Never returns the token.", {"account": ACCOUNT})
def t_whoami(args):
    a = idn().get(args.get("account"))
    info = lg.userinfo(idn(), a)
    return {"account": a.public(), "userinfo": {k: v for k, v in info.items()
                                                if k in ("sub", "name", "given_name",
                                                         "family_name", "locale", "picture")}}


@tool("linkedin_check_connection",
      "Check the configured token: validity, expiry, scopes (needs the app's client id+secret "
      "in the tokens file; without them this tool says so instead of failing). Never returns "
      "the token. Does NOT cover post analytics or listing past posts: LinkedIn gates those "
      "behind its partner-only Community Management API, which this connector does not use.",
      {"account": ACCOUNT})
def t_check(args):
    a = idn().get(args.get("account"))
    out = {"account": a.public()}
    try:
        out["token"] = lg.introspect_token(idn(), a)
    except lg.GraphError as e:
        out["token"] = "not checked: %s" % e
    return out


@tool("linkedin_get_post",
      "Read back one of your own posts by its URN (e.g. the id returned by "
      "linkedin_create_post). There is no 'list my posts' tool: LinkedIn does not expose "
      "that for a self-serve personal-profile app.",
      {"account": ACCOUNT, "id": S("string", "Post URN, e.g. urn:li:share:123... or "
                                             "urn:li:ugcPost:123...")},
      required=["id"])
def t_get(args):
    a = idn().get(args.get("account"))
    return lg.get_post(idn(), a, args["id"])


# ------------------------------------------------------------------ write tools

@tool("linkedin_upload_image",
      "Upload one image (local file on this computer, or a public image URL) to LinkedIn's "
      "media library for use in a post. Not visible to anyone by itself. Returns an image "
      "URN to pass as image_asset_urn to linkedin_create_post. Always actually uploads (no "
      "dry run: nothing is published by this alone).",
      {"account": ACCOUNT, "path": S("string", "Local file path (~ allowed)"),
       "url": S("string", "Public image URL")}, annotations=WR)
def t_upload_image(args):
    a = idn().get(args.get("account"))
    if not (args.get("path") or args.get("url")):
        raise lg.GraphError("Give path or url.")
    if args.get("path"):
        urn = lg.upload_image_from_path(idn(), a, args["path"])
    else:
        urn = lg.upload_image_from_url(idn(), a, args["url"])
    log("upload_image -> %s" % urn)
    return {"image_urn": urn}


@tool("linkedin_create_post",
      "Create a post on your personal LinkedIn profile: text, optionally with one image "
      "(image_asset_urn from linkedin_upload_image) or one link (shown as an article card). "
      "LinkedIn has NO draft/unpublished state and NO scheduling via API: without confirm=true "
      "nothing is sent to LinkedIn at all (pure preview). With confirm=true the post is PUBLIC "
      "immediately. Only confirm after the user approved the exact text, image/link and "
      "visibility.",
      {"account": ACCOUNT,
       "commentary": S("string", "Post text"),
       "visibility": S("string", "PUBLIC (anyone) or CONNECTIONS (1st-degree only)",
                       enum=["PUBLIC", "CONNECTIONS"], default="PUBLIC"),
       "image_asset_urn": S("string", "From linkedin_upload_image (optional)"),
       "link_url": S("string", "Link to show as an article card (optional; ignored if "
                               "image_asset_urn is set)"),
       "link_title": S("string", "Title for the link card (optional)"),
       "link_description": S("string", "Description for the link card (optional)"),
       "confirm": CONFIRM},
      required=["commentary"], annotations=WR)
def t_create(args):
    a = idn().get(args.get("account"))
    visibility = args.get("visibility", "PUBLIC")
    details = {"account": a.public(), "commentary": args["commentary"], "visibility": visibility,
               "image_asset_urn": args.get("image_asset_urn"), "link_url": args.get("link_url"),
               "link_title": args.get("link_title"), "link_description": args.get("link_description")}
    if not args.get("confirm"):
        return dry("create LinkedIn post (PUBLISH immediately, no draft state exists)", details)
    r = lg.create_post(idn(), a, args["commentary"], visibility, args.get("link_url"),
                       args.get("link_title"), args.get("link_description"),
                       args.get("image_asset_urn"))
    log("create_post -> %s" % r.get("id"))
    return dict(r, visibility=visibility, visible_to_public=(visibility == "PUBLIC"))


@tool("linkedin_delete_post",
      "Delete one of your own posts by URN. Cannot be undone, and unlike the Meta connector "
      "there is no 'unpublished' state to fall back to: the post was public from the moment "
      "it was created. Dry run unless confirm=true.",
      {"account": ACCOUNT, "id": S("string", "Post URN"), "confirm": CONFIRM},
      required=["id"], annotations=DEL)
def t_delete(args):
    a = idn().get(args.get("account"))
    if not args.get("confirm"):
        try:
            obj = lg.get_post(idn(), a, args["id"])
        except lg.GraphError as e:
            obj = {"lookup_error": str(e)}
        return dry("DELETE LinkedIn post", {"account": a.public(), "object": obj})
    r = lg.delete_post(idn(), a, args["id"])
    log("delete_post %s -> %s" % (args["id"], r))
    return r


# ------------------------------------------------------------------ JSON-RPC over stdio

def result_content(obj, is_error=False):
    text = obj if isinstance(obj, str) else json.dumps(obj, ensure_ascii=False, indent=1)
    if IDN is not None:
        text = IDN.rest.scrub(text)
    return {"content": [{"type": "text", "text": text}], "isError": is_error}


def handle(msg):
    method = msg.get("method")
    params = msg.get("params") or {}
    if method == "initialize":
        v = params.get("protocolVersion")
        return {"protocolVersion": v if v in PROTOCOL_VERSIONS else PROTOCOL_VERSIONS[0],
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
                "instructions": "LinkedIn organic tools for a PERSONAL profile (start with "
                                "linkedin_whoami). Write tools are dry runs unless "
                                "confirm=true; never pass confirm=true without the user's "
                                "explicit approval of that exact action. LinkedIn publishes "
                                "posts immediately: there is no unpublished/draft state like "
                                "the Meta connector has, so a dry run truly sends nothing."}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": TOOLS}
    if method == "tools/call":
        name = params.get("name")
        fn = HANDLERS.get(name)
        if not fn:
            return result_content("Unknown tool: %s" % name, True)
        try:
            return result_content(fn(params.get("arguments") or {}))
        except lg.GraphError as e:
            return result_content("LinkedIn API error: %s" % e, True)
        except Exception as e:  # never leak tracebacks with secrets
            log("internal error in %s: %s" % (name, traceback.format_exc()))
            return result_content("Internal error: %s" % (IDN.rest.scrub(e) if IDN else e), True)
    if method in ("resources/list",):
        return {"resources": []}
    if method in ("prompts/list",):
        return {"prompts": []}
    raise KeyError(method)


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            continue
        if "id" not in msg:  # notification
            continue
        try:
            resp = {"jsonrpc": "2.0", "id": msg["id"], "result": handle(msg)}
        except KeyError:
            resp = {"jsonrpc": "2.0", "id": msg["id"],
                    "error": {"code": -32601, "message": "Method not found"}}
        except Exception as e:
            resp = {"jsonrpc": "2.0", "id": msg["id"],
                    "error": {"code": -32603, "message": str(e)[:200]}}
        sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
