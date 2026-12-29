#!/usr/bin/env python3
"""
meta-organic MCP server (stdio). Thin wrapper over the Meta Graph API for
ORGANIC content: Facebook Pages and Instagram professional accounts.

Run:  META_TOKENS_FILE=~/.config/<client>/meta-tokens.env python3 server.py
No third-party dependencies (Python 3.9+). Logs go to stderr only and never
contain tokens.

Safety: every tool that writes is a DRY RUN unless confirm=true is passed.
Facebook posts default to UNPUBLISHED (hidden). Instagram defaults to a
container only (invisible, expires in 24 h).
"""
import json
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import meta_graph as mg  # noqa: E402

SERVER_NAME = "meta-organic"
SERVER_VERSION = "0.2.0"
PROTOCOL_VERSIONS = ["2025-06-18", "2025-03-26", "2024-11-05"]

ACC = None


def acc():
    global ACC
    if ACC is None:
        ACC = mg.Accounts.load()
    return ACC


def log(msg):
    text = ACC.graph.scrub(msg) if ACC is not None else str(msg)
    sys.stderr.write("[meta-organic] %s\n" % text)
    sys.stderr.flush()


# ------------------------------------------------------------------ schema helpers

def S(type_, desc, **kw):
    d = {"type": type_, "description": desc}
    d.update(kw)
    return d


ACCOUNT = S("string", "Account key from meta_list_accounts (e.g. 'brand'). "
                      "Optional when only one account or a default is configured.")
PLATFORM = S("string", "facebook or instagram", enum=["facebook", "instagram"])
CONFIRM = S("boolean", "Must be true to actually call Meta. Without it the tool only "
                       "shows what it would do (dry run). Set true ONLY after the user "
                       "explicitly approved this exact action.", default=False)
LIMIT = S("integer", "How many items (1-100)", default=10, minimum=1, maximum=100)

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
                         "tool again with the same arguments plus confirm=true."}


# ------------------------------------------------------------------ read tools

@tool("meta_list_accounts",
      "List configured Facebook Pages and their linked Instagram accounts (ids, names). "
      "Start here to learn account keys. Never returns tokens.", {})
def t_list_accounts(args):
    a = acc()
    a.resolve(force=True)
    return {"default_account": a.default,
            "accounts": [x.public() for x in a.items.values()]}


@tool("meta_check_connection",
      "Check the token of an account: type, validity, expiry, data-access expiry, "
      "permissions, and Instagram publishing quota. Never returns the token.",
      {"account": ACCOUNT})
def t_check(args):
    a = acc().get(args.get("account"))
    out = {"account": a.public(), "token": mg.token_status(acc(), a)}
    if a.ig_id:
        try:
            out["instagram_publishing_limit"] = mg.ig_publishing_limit(acc(), a)
        except mg.GraphError as e:
            out["instagram_publishing_limit"] = "error: %s" % e
    return out


@tool("meta_list_posts",
      "Read recent posts. facebook: published Page posts with comment/reaction counts "
      "(set include_scheduled to also list scheduled ones). instagram: recent media.",
      {"account": ACCOUNT, "platform": PLATFORM, "limit": LIMIT,
       "include_scheduled": S("boolean", "Facebook only: also list scheduled posts", default=False)},
      required=["platform"])
def t_list_posts(args):
    a = acc().get(args.get("account"))
    n = int(args.get("limit", 10))
    if args["platform"] == "facebook":
        out = {"posts": mg.list_fb_posts(acc(), a, n)}
        if args.get("include_scheduled"):
            out["scheduled"] = mg.list_fb_scheduled(acc(), a, n)
        return out
    a = acc().ig(args.get("account"))
    return {"media": mg.list_ig_media(acc(), a, n)}


@tool("meta_get_object",
      "Read one object by id (post, photo, IG media, comment, IG container) with optional fields, "
      "e.g. fields='id,message,is_published' or 'status_code' for an IG container.",
      {"account": ACCOUNT, "id": S("string", "Object id"),
       "fields": S("string", "Comma-separated Graph API fields (optional)")},
      required=["id"])
def t_get(args):
    a = acc().get(args.get("account"))
    return mg.get_object(acc(), a, args["id"], args.get("fields"))


@tool("meta_list_comments",
      "Read comments under one post (facebook post id or instagram media id), with replies. "
      "Get ids from meta_list_posts.",
      {"account": ACCOUNT, "platform": PLATFORM,
       "post_id": S("string", "Facebook post id or Instagram media id"), "limit": LIMIT},
      required=["platform", "post_id"])
def t_comments(args):
    a = acc().get(args.get("account"))
    n = int(args.get("limit", 50))
    if args["platform"] == "facebook":
        return {"comments": mg.fb_comments(acc(), a, args["post_id"], n)}
    return {"comments": mg.ig_comments(acc(), a, args["post_id"], n)}


@tool("meta_page_insights",
      "Facebook Page insights. Default metrics (working ones; page_impressions* are switched "
      "off by Meta): " + ", ".join(mg.PAGE_METRICS) + ". Default range last 28 days.",
      {"account": ACCOUNT,
       "metrics": S("array", "Metric names (optional)", items={"type": "string"}),
       "period": S("string", "day | week | days_28", default="day"),
       "date_preset": S("string", "e.g. last_7d, last_28d, last_90d (ignored if since/until)"),
       "since": S("string", "ISO date/time or unix seconds"),
       "until": S("string", "ISO date/time or unix seconds")})
def t_page_insights(args):
    a = acc().get(args.get("account"))
    return {"page": a.public(), "insights": mg.page_insights(
        acc(), a, args.get("metrics"), args.get("period", "day"),
        args.get("since"), args.get("until"), args.get("date_preset"))}


@tool("meta_ig_insights",
      "Instagram account insights (total values) plus followers and media count. Default "
      "metrics: " + ", ".join(mg.IG_ACCOUNT_METRICS) + ". Max 30 days per request.",
      {"account": ACCOUNT,
       "metrics": S("array", "Metric names (optional)", items={"type": "string"}),
       "days": S("integer", "Last N days (default 28, max 30) if since/until not given", default=28),
       "since": S("string", "ISO date/time or unix seconds"),
       "until": S("string", "ISO date/time or unix seconds")})
def t_ig_insights(args):
    a = acc().ig(args.get("account"))
    return mg.ig_account_insights(acc(), a, args.get("metrics"), args.get("since"),
                                  args.get("until"), args.get("days", 28))


@tool("meta_post_insights",
      "Insights of one Facebook post or Instagram media. Defaults: facebook "
      + ", ".join(mg.FB_POST_METRICS) + "; instagram " + ", ".join(mg.IG_MEDIA_METRICS) + ".",
      {"account": ACCOUNT, "platform": PLATFORM, "id": S("string", "Post or media id"),
       "metrics": S("array", "Metric names (optional)", items={"type": "string"})},
      required=["platform", "id"])
def t_post_insights(args):
    a = acc().get(args.get("account"))
    return {"insights": mg.object_insights(acc(), a, args["id"], args["platform"], args.get("metrics"))}


# ------------------------------------------------------------------ write tools

@tool("meta_fb_create_post",
      "Create a Facebook Page post: text/link, or single photo (image_url must be public). "
      "mode: 'unpublished' (DEFAULT, hidden from everyone, good for previews/tests), "
      "'schedule' (needs scheduled_time, 10 min to 30 days ahead), 'publish' (PUBLIC now). "
      "Dry run unless confirm=true; only confirm after the user approved the exact text, image and time.",
      {"account": ACCOUNT,
       "message": S("string", "Post text (caption for photos)"),
       "image_url": S("string", "Public image URL for a photo post (optional)"),
       "link": S("string", "Link to attach to a text post (optional)"),
       "mode": S("string", "unpublished | schedule | publish", enum=["unpublished", "schedule", "publish"],
                 default="unpublished"),
       "scheduled_time": S("string", "For mode=schedule: ISO-8601 with timezone, e.g. "
                                     "2026-12-10T10:00:00+02:00, or unix seconds"),
       "confirm": CONFIRM},
      annotations=WR)
def t_fb_create(args):
    a = acc().get(args.get("account"))
    mode = args.get("mode", "unpublished")
    if mode == "schedule" and not args.get("scheduled_time"):
        raise mg.GraphError("mode=schedule needs scheduled_time.")
    sched = args.get("scheduled_time") if mode == "schedule" else None
    details = {"page": a.page_name or a.page_id, "page_id": a.page_id, "mode": mode,
               "message": args.get("message"), "image_url": args.get("image_url"),
               "link": args.get("link")}
    if sched:
        details["scheduled_time_utc"] = mg.iso(mg.to_unix(sched))
    if not args.get("confirm"):
        return dry("create Facebook post (%s)" % mode, details)
    r = mg.fb_create_post(acc(), a, args.get("message"), args.get("image_url"), args.get("link"),
                          published=(mode == "publish"), scheduled_time=sched)
    log("fb_create_post %s on %s -> %s" % (mode, a.page_id, r.get("id")))
    return dict(r, mode=mode, visible_to_public=(mode == "publish"))


@tool("meta_fb_delete",
      "Delete a Facebook Page post or photo (published, unpublished or scheduled). Cannot be undone. "
      "Dry run unless confirm=true. Instagram posts cannot be deleted via API.",
      {"account": ACCOUNT, "id": S("string", "Post id (pageid_postid) or photo id"), "confirm": CONFIRM},
      required=["id"], annotations=DEL)
def t_fb_delete(args):
    a = acc().get(args.get("account"))
    if not args.get("confirm"):
        try:
            obj = mg.get_object(acc(), a, args["id"], "id,message,created_time,is_published")
        except mg.GraphError as e:
            obj = {"lookup_error": str(e)}
        return dry("DELETE Facebook object", {"page_id": a.page_id, "object": obj})
    r = mg.fb_delete(acc(), a, args["id"])
    log("fb_delete %s -> %s" % (args["id"], r))
    return r


def make_container(a, args):
    if (args.get("media_type") or "IMAGE").upper() == "CAROUSEL":
        return mg.ig_create_carousel(acc(), a, args.get("media_urls") or [], args.get("caption"))
    if args.get("media_file"):
        if (args.get("media_type") or "").upper() != "REELS":
            raise mg.GraphError("media_file works only with media_type=REELS.")
        return mg.ig_create_reel_from_file(acc(), a, args["media_file"], args.get("caption"))
    if not args.get("media_url"):
        raise mg.GraphError("Need media_url, media_file (REELS) or container_id.")
    return mg.ig_create_container(acc(), a, args["media_url"], args.get("caption"),
                                  args.get("media_type", "IMAGE"))


@tool("meta_ig_publish",
      "Instagram publishing in two steps. Without confirm: creates a media CONTAINER only "
      "(nobody sees it; expires in 24 h) and returns container_id and status, so the media "
      "is validated. With confirm=true: publishes (PUBLIC, cannot be deleted via API) the given "
      "container_id, or creates and publishes a new one. Reels can come from a public media_url "
      "or a local media_file. Confirm only after the user approved "
      "the exact media and caption.",
      {"account": ACCOUNT,
       "media_url": S("string", "Public URL of JPEG image (IMAGE/STORIES) or MP4 video (REELS/STORIES)"),
       "caption": S("string", "Caption (not used for STORIES)"),
       "media_type": S("string", "IMAGE | REELS | STORIES | CAROUSEL", enum=["IMAGE", "REELS", "STORIES", "CAROUSEL"],
                       default="IMAGE"),
       "media_file": S("string", "For REELS: path to a local .mp4/.mov on this computer (uploaded "
                       "directly, no public URL needed; ~ allowed). Without confirm only an "
                       "invisible container is created."),
       "media_urls": S("array", "For a CAROUSEL: 2-10 items (use media_type=CAROUSEL): public image/MP4 URLs, "
                       "or local .mp4/.mov paths on this computer for videos",
                       items={"type": "string"}),
       "container_id": S("string", "Existing FINISHED container to publish (from a previous call)"),
       "confirm": CONFIRM},
      annotations=WR)
def t_ig_publish(args):
    a = acc().ig(args.get("account"))
    cid = args.get("container_id")
    if not args.get("confirm"):
        if cid:
            return dry("PUBLISH Instagram container", {
                "ig_username": a.ig_username, "container_id": cid,
                "status_code": mg.ig_container_status(acc(), a, cid)})
        c = make_container(a, args)
        log("ig_container on %s -> %s %s" % (a.ig_id, c["container_id"], c["status_code"]))
        return {"dry_run": True, "published": False, "ig_username": a.ig_username,
                "container_id": c["container_id"], "status_code": c["status_code"],
                "caption": args.get("caption"), "media": args.get("media_urls") or args.get("media_url"),
                "next_step": "Container is invisible. After the user explicitly approves, call "
                             "again with container_id and confirm=true to publish publicly."}
    if not cid:
        cid = make_container(a, args)["container_id"]
    r = mg.ig_publish_container(acc(), a, cid)
    log("ig_publish %s -> %s" % (cid, r.get("id")))
    return dict(r, published=True, container_id=cid)


@tool("meta_reply_comment",
      "Reply publicly to a comment (Facebook comment or Instagram comment). Dry run unless "
      "confirm=true; confirm only after the user approved the exact reply text.",
      {"account": ACCOUNT, "platform": PLATFORM, "comment_id": S("string", "Comment id"),
       "message": S("string", "Reply text"), "confirm": CONFIRM},
      required=["platform", "comment_id", "message"], annotations=WR)
def t_reply(args):
    a = acc().get(args.get("account"))
    if not args.get("confirm"):
        try:
            c = mg.get_object(acc(), a, args["comment_id"],
                              "id,message,from" if args["platform"] == "facebook" else "id,text,username")
        except mg.GraphError as e:
            c = {"lookup_error": str(e)}
        return dry("reply to %s comment (PUBLIC)" % args["platform"],
                   {"comment": c, "reply": args["message"]})
    r = mg.reply_comment(acc(), a, args["platform"], args["comment_id"], args["message"])
    log("reply %s -> %s" % (args["comment_id"], r.get("id")))
    return r


@tool("meta_hide_comment",
      "Hide (or unhide) a comment on Facebook or Instagram. Dry run unless confirm=true.",
      {"account": ACCOUNT, "platform": PLATFORM, "comment_id": S("string", "Comment id"),
       "hide": S("boolean", "true = hide, false = unhide", default=True), "confirm": CONFIRM},
      required=["platform", "comment_id"], annotations=WR)
def t_hide(args):
    a = acc().get(args.get("account"))
    hide = args.get("hide", True)
    if not args.get("confirm"):
        return dry("%s %s comment" % ("hide" if hide else "unhide", args["platform"]),
                   {"comment_id": args["comment_id"]})
    return mg.hide_comment(acc(), a, args["platform"], args["comment_id"], hide)


# ------------------------------------------------------------------ ADS (Marketing API)
# Fallback for ad accounts where Meta's official Ads MCP is not enabled yet.
# Reads are free. Creates are ALWAYS PAUSED (nothing spends). Switching to ACTIVE
# needs META_ADS_ALLOW_ACTIVATE=1 in the tokens file AND confirm + spend_ok.

import meta_ads as ma  # noqa: E402

ADS = None


def ads():
    global ADS
    if ADS is None:
        a = acc()
        ADS = ma.Ads(a.cfg, a.graph)
    return ADS


AD_ACCOUNT = S("string", "Ad account id (act_123... or 123...). Get it from meta_ads_list_accounts.")
MONEY = "in normal currency units of the ad account, e.g. 150 = 150 UAH (converted automatically)"


@tool("meta_ads_list_accounts",
      "List ad accounts reachable with the configured ads tokens: id, name, status, currency, "
      "amount spent, payment method present, owning business. Start here for ads.", {})
def t_ads_accounts(args):
    return ma.list_accounts(ads())


@tool("meta_ads_list",
      "List campaigns, ad sets or ads of an ad account (optionally inside one campaign/ad set), "
      "with status and budgets.",
      {"ad_account": AD_ACCOUNT,
       "level": S("string", "campaign | adset | ad", enum=["campaign", "adset", "ad"], default="campaign"),
       "statuses": S("array", "effective_status filter, e.g. ['ACTIVE','PAUSED']", items={"type": "string"}),
       "campaign_id": S("string", "Only inside this campaign (optional)"),
       "adset_id": S("string", "Only inside this ad set (optional)"),
       "limit": LIMIT},
      required=["ad_account"])
def t_ads_list(args):
    return {"items": ma.list_objects(ads(), args["ad_account"], args.get("level", "campaign"),
                                     args.get("statuses"), int(args.get("limit", 25)),
                                     args.get("campaign_id"), args.get("adset_id"))}


@tool("meta_ads_get",
      "Read one ads object (campaign, ad set, ad, creative) by id with optional fields.",
      {"ad_account": AD_ACCOUNT, "id": S("string", "Object id"),
       "fields": S("string", "Comma-separated fields (optional)")},
      required=["ad_account", "id"])
def t_ads_get(args):
    return ma.get_object(ads(), args["ad_account"], args["id"], args.get("fields"))


@tool("meta_ads_insights",
      "Performance (spend, impressions, reach, clicks, CTR, CPC, CPM, actions...) for the ad "
      "account or one campaign/ad set/ad. Default last 28 days.",
      {"ad_account": AD_ACCOUNT,
       "object_id": S("string", "Campaign/ad set/ad id (optional; default = whole account)"),
       "level": S("string", "Break rows down by: account | campaign | adset | ad",
                  enum=["account", "campaign", "adset", "ad"]),
       "date_preset": S("string", "today, yesterday, last_7d, last_14d, last_28d, last_90d, this_month, last_month, maximum"),
       "since": S("string", "YYYY-MM-DD (with until)"), "until": S("string", "YYYY-MM-DD"),
       "fields": S("array", "Metrics (optional)", items={"type": "string"}),
       "breakdowns": S("array", "e.g. ['age','gender'] or ['publisher_platform']", items={"type": "string"}),
       "time_increment": S("string", "'1' = one row per day, 'monthly', 'all_days'")},
      required=["ad_account"])
def t_ads_insights(args):
    return {"rows": ma.insights(ads(), args["ad_account"], args.get("object_id"), args.get("level"),
                                args.get("date_preset"), args.get("since"), args.get("until"),
                                args.get("fields"), args.get("breakdowns"), args.get("time_increment"))}


@tool("meta_ads_search_targeting",
      "Find targeting ids: interests (adinterest) or places (adgeolocation) by text.",
      {"ad_account": AD_ACCOUNT, "q": S("string", "Search text, e.g. 'yoga' or 'Kyiv'"),
       "kind": S("string", "adinterest | adgeolocation", enum=["adinterest", "adgeolocation"],
                 default="adinterest")},
      required=["ad_account", "q"])
def t_ads_search(args):
    return {"results": ma.search_targeting(ads(), args["ad_account"], args["q"],
                                           args.get("kind", "adinterest"))}


@tool("meta_ads_estimate_audience",
      "Estimate audience size for a targeting spec before creating an ad set.",
      {"ad_account": AD_ACCOUNT,
       "targeting": S("object", "Targeting spec, e.g. {'geo_locations':{'countries':['UA']},'age_min':25}"),
       "optimization_goal": S("string", "e.g. LINK_CLICKS, REACH, OFFSITE_CONVERSIONS", default="LINK_CLICKS")},
      required=["ad_account", "targeting"])
def t_ads_estimate(args):
    return ma.delivery_estimate(ads(), args["ad_account"], args["targeting"],
                                args.get("optimization_goal", "LINK_CLICKS"))


@tool("meta_ads_preview",
      "Preview link (opens in a browser, valid ~24 h) of an ad or creative.",
      {"ad_account": AD_ACCOUNT, "id": S("string", "Ad id or creative id"),
       "ad_format": S("string", "MOBILE_FEED_STANDARD, DESKTOP_FEED_STANDARD, INSTAGRAM_STANDARD, "
                                "INSTAGRAM_STORY, FACEBOOK_STORY_MOBILE", default="MOBILE_FEED_STANDARD")},
      required=["ad_account", "id"])
def t_ads_preview(args):
    return {"previews": ma.preview(ads(), args["ad_account"], args["id"],
                                   args.get("ad_format", "MOBILE_FEED_STANDARD"))}


@tool("meta_ads_create_campaign",
      "Create a campaign, ALWAYS PAUSED (spends nothing). Objectives: OUTCOME_AWARENESS, "
      "OUTCOME_TRAFFIC, OUTCOME_ENGAGEMENT, OUTCOME_LEADS, OUTCOME_SALES, OUTCOME_APP_PROMOTION. "
      "Budget here = campaign budget (Advantage+); leave empty to set budgets on ad sets. "
      "Dry run unless confirm=true.",
      {"ad_account": AD_ACCOUNT, "name": S("string", "Campaign name"),
       "objective": S("string", "OUTCOME_* objective"),
       "special_ad_categories": S("array", "[] normally; HOUSING, EMPLOYMENT, CREDIT, "
                                  "ISSUES_ELECTIONS_POLITICS if relevant", items={"type": "string"}),
       "daily_budget": S("number", "Optional campaign daily budget " + MONEY),
       "lifetime_budget": S("number", "Optional campaign lifetime budget " + MONEY),
       "confirm": CONFIRM},
      required=["ad_account", "name", "objective"], annotations=WR)
def t_ads_campaign(args):
    a = ads()
    d = {k: args.get(k) for k in ("ad_account", "name", "objective", "special_ad_categories",
                                  "daily_budget", "lifetime_budget")}
    d["status"] = "PAUSED (forced)"
    if not args.get("confirm"):
        a.token_for(args["ad_account"])
        return dry("create PAUSED campaign", d)
    r = ma.create_campaign(a, args["ad_account"], args["name"], args["objective"],
                           args.get("special_ad_categories"), args.get("daily_budget"),
                           args.get("lifetime_budget"))
    log("ads create_campaign -> %s" % r.get("id"))
    return dict(r, status="PAUSED")


@tool("meta_ads_create_adset",
      "Create an ad set, ALWAYS PAUSED. Needs targeting (at least geo_locations), "
      "optimization_goal (e.g. LINK_CLICKS, LANDING_PAGE_VIEWS, REACH, IMPRESSIONS, "
      "POST_ENGAGEMENT, LEAD_GENERATION, OFFSITE_CONVERSIONS) and a budget unless the campaign "
      "has one. Dry run unless confirm=true.",
      {"ad_account": AD_ACCOUNT, "campaign_id": S("string", "Parent campaign id"),
       "name": S("string", "Ad set name"),
       "targeting": S("object", "Targeting spec, e.g. {'geo_locations':{'countries':['UA']},"
                                "'age_min':25,'age_max':45,'interests':[{'id':'...','name':'...'}]}"),
       "optimization_goal": S("string", "Optimization goal"),
       "billing_event": S("string", "Usually IMPRESSIONS", default="IMPRESSIONS"),
       "daily_budget": S("number", "Daily budget " + MONEY),
       "lifetime_budget": S("number", "Lifetime budget " + MONEY + " (needs end_time)"),
       "start_time": S("string", "ISO-8601 with timezone (optional)"),
       "end_time": S("string", "ISO-8601 with timezone (optional; required with lifetime_budget)"),
       "promoted_object": S("object", "e.g. {'page_id':'...'} or {'pixel_id':'...','custom_event_type':'PURCHASE'}"),
       "destination_type": S("string", "Optional, e.g. WEBSITE, MESSENGER, INSTAGRAM_PROFILE"),
       "confirm": CONFIRM},
      required=["ad_account", "campaign_id", "name", "targeting", "optimization_goal"], annotations=WR)
def t_ads_adset(args):
    a = ads()
    keys = ("ad_account", "campaign_id", "name", "targeting", "optimization_goal", "billing_event",
            "daily_budget", "lifetime_budget", "start_time", "end_time", "promoted_object",
            "destination_type")
    if not args.get("confirm"):
        a.token_for(args["ad_account"])
        d = {k: args.get(k) for k in keys if args.get(k) is not None}
        d["status"] = "PAUSED (forced)"
        return dry("create PAUSED ad set", d)
    r = ma.create_adset(a, args["ad_account"], args["campaign_id"], args["name"], args["targeting"],
                        args["optimization_goal"], args.get("billing_event", "IMPRESSIONS"),
                        args.get("daily_budget"), args.get("lifetime_budget"), args.get("start_time"),
                        args.get("end_time"), args.get("promoted_object"), args.get("destination_type"))
    log("ads create_adset -> %s" % r.get("id"))
    return dict(r, status="PAUSED")


@tool("meta_ads_upload_image",
      "Upload an image to the ad account image library (local file on this computer or a public "
      "URL). Returns image_hash for meta_ads_create_creative. Spends nothing, invisible to the public.",
      {"ad_account": AD_ACCOUNT, "path": S("string", "Local file path (~ allowed)"),
       "url": S("string", "Public image URL")},
      required=["ad_account"], annotations=WR)
def t_ads_image(args):
    if not (args.get("path") or args.get("url")):
        raise mg.GraphError("Give path or url.")
    return ma.upload_image(ads(), args["ad_account"], args.get("path"), args.get("url"))


@tool("meta_ads_create_creative",
      "Create an ad creative (spends nothing, not public by itself). Three ways: "
      "1) promote an existing Facebook post: object_story_id='PAGEID_POSTID'; "
      "2) promote an existing Instagram post: source_instagram_media_id + instagram_user_id (+ page_id); "
      "3) new link ad: page_id + link + message/headline + image_hash (from meta_ads_upload_image) "
      "or picture URL, optional call_to_action (LEARN_MORE, SHOP_NOW, SIGN_UP, CONTACT_US, BOOK_TRAVEL, "
      "MESSAGE_PAGE...). Dry run unless confirm=true.",
      {"ad_account": AD_ACCOUNT, "name": S("string", "Creative name"),
       "page_id": S("string", "Facebook Page id the ad runs from"),
       "instagram_user_id": S("string", "Instagram account id to show the ad from (optional)"),
       "object_story_id": S("string", "Existing FB post to promote: PAGEID_POSTID"),
       "source_instagram_media_id": S("string", "Existing IG media id to promote"),
       "link": S("string", "Destination URL"), "message": S("string", "Primary text"),
       "headline": S("string", "Headline"), "description": S("string", "Description"),
       "image_hash": S("string", "From meta_ads_upload_image"),
       "picture": S("string", "Public image URL (if no image_hash)"),
       "call_to_action": S("string", "CTA type"), "confirm": CONFIRM},
      required=["ad_account", "name"], annotations=WR)
def t_ads_creative(args):
    a = ads()
    keys = ("page_id", "object_story_id", "instagram_user_id", "source_instagram_media_id", "link",
            "message", "headline", "description", "image_hash", "picture", "call_to_action")
    if not args.get("confirm"):
        a.token_for(args["ad_account"])
        return dry("create ad creative", {k: args.get(k) for k in ("ad_account", "name") + keys
                                          if args.get(k) is not None})
    r = ma.create_creative(a, args["ad_account"], args["name"], **{k: args.get(k) for k in keys})
    log("ads create_creative -> %s" % r.get("id"))
    return r


@tool("meta_ads_create_ad",
      "Create an ad (ad set + creative), ALWAYS PAUSED. Dry run unless confirm=true. "
      "After creating, show meta_ads_preview to the user.",
      {"ad_account": AD_ACCOUNT, "adset_id": S("string", "Ad set id"),
       "creative_id": S("string", "Creative id"), "name": S("string", "Ad name"), "confirm": CONFIRM},
      required=["ad_account", "adset_id", "creative_id", "name"], annotations=WR)
def t_ads_ad(args):
    a = ads()
    if not args.get("confirm"):
        a.token_for(args["ad_account"])
        return dry("create PAUSED ad", {k: args[k] for k in ("ad_account", "adset_id", "creative_id", "name")})
    r = ma.create_ad(a, args["ad_account"], args["adset_id"], args["creative_id"], args["name"])
    log("ads create_ad -> %s" % r.get("id"))
    return dict(r, status="PAUSED")


@tool("meta_ads_update",
      "Change a campaign/ad set/ad: name, budget, end_time, targeting, or status PAUSED/ARCHIVED. "
      "Status ACTIVE (= starts spending money) is refused unless META_ADS_ALLOW_ACTIVATE=1 is set "
      "in the tokens file AND spend_ok=true; ask the user first, naming the budget. Raising the "
      "budget of a running object also spends more: confirm only after an explicit yes. "
      "Dry run unless confirm=true.",
      {"ad_account": AD_ACCOUNT, "id": S("string", "Campaign, ad set or ad id"),
       "name": S("string", "New name"),
       "status": S("string", "PAUSED | ARCHIVED | ACTIVE", enum=["PAUSED", "ARCHIVED", "ACTIVE"]),
       "daily_budget": S("number", "New daily budget " + MONEY),
       "lifetime_budget": S("number", "New lifetime budget " + MONEY),
       "end_time": S("string", "ISO-8601 end time"),
       "targeting": S("object", "New full targeting spec (ad sets)"),
       "spend_ok": S("boolean", "Required with status=ACTIVE: the user explicitly agreed to start spending", default=False),
       "confirm": CONFIRM},
      required=["ad_account", "id"], annotations=WR)
def t_ads_update(args):
    a = ads()
    acct = args["ad_account"]
    changes = {"name": args.get("name"), "status": args.get("status"),
               "daily_budget": a.to_minor(acct, args.get("daily_budget")),
               "lifetime_budget": a.to_minor(acct, args.get("lifetime_budget")),
               "end_time": args.get("end_time"), "targeting": args.get("targeting")}
    changes = {k: v for k, v in changes.items() if v is not None}
    if not changes:
        raise mg.GraphError("Nothing to change.")
    if changes.get("status") == "ACTIVE":
        if not a.allow_activate:
            raise mg.GraphError("Activation is switched off for this connector (it would spend money). "
                                "Launch it in Ads Manager, or add META_ADS_ALLOW_ACTIVATE=1 to the tokens file.")
        if args.get("confirm") and not args.get("spend_ok"):
            raise mg.GraphError("status=ACTIVE needs spend_ok=true (user's explicit yes to spend).")
    if not args.get("confirm"):
        cur = ma.get_object(a, acct, args["id"], "id,name,status,effective_status")
        human = dict(changes)
        for k in ("daily_budget", "lifetime_budget"):
            if k in human:
                human[k] = a.human(acct, human[k])
        return dry("update ads object", {"object": cur, "changes": human})
    r = ma.update(a, acct, args["id"], changes)
    log("ads update %s %s -> %s" % (args["id"], sorted(changes), r))
    return dict(r, changed=sorted(changes))


@tool("meta_ads_delete",
      "Delete a PAUSED campaign/ad set/ad/creative (e.g. a test draft). Refuses ACTIVE objects. "
      "Cannot be undone. Dry run unless confirm=true.",
      {"ad_account": AD_ACCOUNT, "id": S("string", "Object id"), "confirm": CONFIRM},
      required=["ad_account", "id"], annotations=DEL)
def t_ads_delete(args):
    a = ads()
    try:
        cur = ma.get_object(a, args["ad_account"], args["id"], "id,name,effective_status")
    except mg.GraphError:
        cur = ma.get_object(a, args["ad_account"], args["id"], "id,name")
    if cur.get("effective_status") == "ACTIVE":
        raise mg.GraphError("Object is ACTIVE: pause it first (meta_ads_update status=PAUSED).")
    if not args.get("confirm"):
        return dry("DELETE ads object", {"object": cur})
    r = ma.delete(a, args["ad_account"], args["id"])
    log("ads delete %s -> %s" % (args["id"], r))
    return r


# ------------------------------------------------------------------ JSON-RPC over stdio

def result_content(obj, is_error=False):
    text = obj if isinstance(obj, str) else json.dumps(obj, ensure_ascii=False, indent=1)
    if ACC is not None:
        text = ACC.graph.scrub(text)
    return {"content": [{"type": "text", "text": text}], "isError": is_error}


def handle(msg):
    method = msg.get("method")
    params = msg.get("params") or {}
    if method == "initialize":
        v = params.get("protocolVersion")
        return {"protocolVersion": v if v in PROTOCOL_VERSIONS else PROTOCOL_VERSIONS[0],
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
                "instructions": "Meta organic tools (Facebook Pages, Instagram; start with "
                                "meta_list_accounts) and ads tools via Marketing API (meta_ads_*; "
                                "start with meta_ads_list_accounts; campaigns/ad sets/ads are always "
                                "created PAUSED). Write tools are dry runs unless confirm=true; "
                                "never pass confirm=true without the user's explicit approval of "
                                "that exact action. Facebook posts default to unpublished."}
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
        except mg.GraphError as e:
            return result_content("Meta API error: %s" % e, True)
        except Exception as e:  # never leak tracebacks with secrets
            log("internal error in %s: %s" % (name, traceback.format_exc()))
            return result_content("Internal error: %s" % (ACC.graph.scrub(e) if ACC else e), True)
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
