"""
meta_ads: small, dependency-free Marketing API client (Meta ads) used by
server.py. Read everything; create campaigns / ad sets / ads ALWAYS PAUSED.

Configuration (same tokens file as the organic part, META_TOKENS_FILE):
  META_ADS_TOKEN_<KEY>      token with ads_read (+ ads_management to create drafts),
                            usually a system-user token. <KEY> is any short name.
  META_SYSTEM_TOKEN_<KEY>   used as a fallback when no META_ADS_TOKEN_* exists.
  META_AD_ACCOUNTS          optional allow-list: act_123,act_456 (others are hidden)
  META_ADS_ALLOW_ACTIVATE   "1" to allow switching objects to ACTIVE (spends money).
                            Off by default: launching is done by a human in Ads Manager.

Money: budgets are given in normal currency units (e.g. 150 = 150 UAH) and
converted to Meta's minor units using the ad account currency.
"""
import base64
import os
import re
import urllib.request

import meta_graph as mg

# Currencies Meta stores without minor units (offset 1).
ZERO_DECIMAL = {"CLP", "COP", "CRC", "HUF", "ISK", "IDR", "JPY", "KRW", "PYG", "TWD", "VND"}

ACCOUNT_FIELDS = ("id,account_id,name,account_status,disable_reason,currency,timezone_name,"
                  "amount_spent,spend_cap,business{id,name},funding_source_details")
CAMPAIGN_FIELDS = ("id,name,objective,status,effective_status,daily_budget,lifetime_budget,"
                   "bid_strategy,special_ad_categories,created_time,start_time,stop_time")
ADSET_FIELDS = ("id,name,campaign_id,status,effective_status,daily_budget,lifetime_budget,"
                "optimization_goal,billing_event,bid_strategy,destination_type,promoted_object,"
                "targeting,start_time,end_time")
AD_FIELDS = ("id,name,adset_id,campaign_id,status,effective_status,creative{id,name},"
             "issues_info,created_time")
INSIGHT_FIELDS = ["spend", "impressions", "reach", "frequency", "clicks", "ctr", "cpc", "cpm",
                  "inline_link_clicks", "cost_per_inline_link_click", "actions",
                  "cost_per_action_type"]
ACCOUNT_STATUS = {1: "ACTIVE", 2: "DISABLED", 3: "UNSETTLED", 7: "PENDING_RISK_REVIEW",
                  8: "PENDING_SETTLEMENT", 9: "IN_GRACE_PERIOD", 100: "PENDING_CLOSURE",
                  101: "CLOSED", 201: "ANY_ACTIVE", 202: "ANY_CLOSED"}

GraphError = mg.GraphError


def act(x):
    x = str(x).strip()
    return x if x.startswith("act_") else "act_" + x


class Ads:
    """Ads tokens + ad account discovery. Never exposes tokens."""

    def __init__(self, cfg, graph):
        self.graph = graph
        self.tokens = {}
        for k, v in cfg.items():
            m = re.match(r"^META_ADS_TOKEN_(\w+)$", k)
            if m and v:
                self.tokens[m.group(1).lower()] = v
        if not self.tokens:
            for k, v in cfg.items():
                m = re.match(r"^META_SYSTEM_TOKEN_(\w+)$", k)
                if m and v:
                    self.tokens[m.group(1).lower()] = v
        allow = cfg.get("META_AD_ACCOUNTS", "")
        self.allow = {act(x) for x in allow.split(",") if x.strip()}
        self.allow_activate = cfg.get("META_ADS_ALLOW_ACTIVATE", "") == "1"
        self.accounts = None  # act_id -> {"token_key":..., "info":...}

    # ---------------------------------------------------------------- discovery
    def discover(self, force=False):
        if self.accounts is not None and not force:
            return self.accounts
        if not self.tokens:
            raise GraphError("No ads token configured: add META_ADS_TOKEN_<KEY> (a system-user "
                             "token with ads_read, ads_management) to the tokens file.")
        found, errors = {}, {}
        for key, tok in self.tokens.items():
            try:
                r = self.graph.call("GET", "me/adaccounts", tok,
                                    {"fields": ACCOUNT_FIELDS, "limit": 100})
                for a in r.get("data", []):
                    if self.allow and a["id"] not in self.allow:
                        continue
                    found.setdefault(a["id"], {"token_key": key, "info": a})
            except GraphError as e:
                errors[key] = str(e)
        self.accounts = found
        self.errors = errors
        return found

    def token_for(self, ad_account):
        aid = act(ad_account)
        accs = self.discover()
        if aid not in accs:
            accs = self.discover(force=True)
        if aid not in accs:
            raise GraphError("Ad account %s is not reachable with the configured ads tokens "
                             "(or not in META_AD_ACCOUNTS). Known: %s"
                             % (aid, ", ".join(sorted(accs)) or "none"))
        return self.tokens[accs[aid]["token_key"]]

    def call(self, method, path, ad_account, params=None):
        return self.graph.call(method, path, self.token_for(ad_account), params)

    def money_factor(self, ad_account):
        info = self.discover()[act(ad_account)]["info"]
        return 1 if info.get("currency") in ZERO_DECIMAL else 100

    def to_minor(self, ad_account, amount):
        if amount is None:
            return None
        return int(round(float(amount) * self.money_factor(ad_account)))

    def human(self, ad_account, minor):
        if minor in (None, ""):
            return None
        info = self.discover()[act(ad_account)]["info"]
        return "%s %s" % (round(int(minor) / self.money_factor(ad_account), 2), info.get("currency"))


# -------------------------------------------------------------------- reads

def list_accounts(ads):
    accs = ads.discover(force=True)
    out = []
    for aid, x in sorted(accs.items()):
        i = dict(x["info"])
        i["account_status"] = ACCOUNT_STATUS.get(i.get("account_status"), i.get("account_status"))
        i["has_payment_method"] = bool(i.pop("funding_source_details", None))
        i["amount_spent"] = ads.human(aid, i.get("amount_spent"))
        i["token"] = x["token_key"]
        out.append(i)
    return {"ad_accounts": out, "token_errors": getattr(ads, "errors", {}),
            "activation_allowed": ads.allow_activate}


def list_objects(ads, ad_account, level, statuses=None, limit=25, campaign_id=None, adset_id=None):
    edge, fields = {"campaign": ("campaigns", CAMPAIGN_FIELDS),
                    "adset": ("adsets", ADSET_FIELDS),
                    "ad": ("ads", AD_FIELDS)}[level]
    parent = adset_id or campaign_id or act(ad_account)
    params = {"fields": fields, "limit": limit}
    if statuses:
        params["effective_status"] = [s.upper() for s in statuses]
    r = ads.call("GET", "%s/%s" % (parent, edge), ad_account, params)
    data = r.get("data", [])
    for o in data:
        for k in ("daily_budget", "lifetime_budget"):
            if o.get(k):
                o[k + "_human"] = ads.human(ad_account, o[k])
    return data


def get_object(ads, ad_account, obj_id, fields=None):
    return ads.call("GET", obj_id, ad_account, {"fields": fields} if fields else None)


def insights(ads, ad_account, object_id=None, level=None, date_preset=None, since=None,
             until=None, fields=None, breakdowns=None, time_increment=None, limit=50):
    params = {"fields": ",".join(fields or INSIGHT_FIELDS), "limit": limit}
    if since and until:
        params["time_range"] = {"since": since, "until": until}
    else:
        params["date_preset"] = date_preset or "last_28d"
    if level:
        params["level"] = level
    if breakdowns:
        params["breakdowns"] = ",".join(breakdowns)
    if time_increment:
        params["time_increment"] = time_increment
    r = ads.call("GET", "%s/insights" % (object_id or act(ad_account)), ad_account, params)
    return r.get("data", [])


def search_targeting(ads, ad_account, q, kind="adinterest", location_types=None, limit=15):
    params = {"type": kind, "q": q, "limit": limit}
    if kind == "adgeolocation":
        params["location_types"] = location_types or ["country", "region", "city"]
    return ads.call("GET", "search", ad_account, params).get("data", [])


def delivery_estimate(ads, ad_account, targeting, optimization_goal="LINK_CLICKS"):
    r = ads.call("GET", "%s/delivery_estimate" % act(ad_account), ad_account,
                 {"targeting_spec": targeting, "optimization_goal": optimization_goal})
    return r.get("data", r)


def preview(ads, ad_account, obj_id, ad_format="MOBILE_FEED_STANDARD"):
    r = ads.call("GET", "%s/previews" % obj_id, ad_account, {"ad_format": ad_format})
    out = []
    for p in r.get("data", []):
        body = p.get("body", "")
        m = re.search(r'src="([^"]+)"', body)
        out.append({"ad_format": ad_format,
                    "preview_url": m.group(1).replace("&amp;", "&") if m else None})
    return out


# -------------------------------------------------------------------- writes (PAUSED only)

def create_campaign(ads, ad_account, name, objective, special_ad_categories=None,
                    daily_budget=None, lifetime_budget=None):
    params = {"name": name, "objective": objective, "status": "PAUSED",
              "special_ad_categories": special_ad_categories or [], "buying_type": "AUCTION"}
    if daily_budget or lifetime_budget:
        params["daily_budget"] = ads.to_minor(ad_account, daily_budget)
        params["lifetime_budget"] = ads.to_minor(ad_account, lifetime_budget)
        params["bid_strategy"] = "LOWEST_COST_WITHOUT_CAP"
    else:
        params["is_adset_budget_sharing_enabled"] = False
    return ads.call("POST", "%s/campaigns" % act(ad_account), ad_account, params)


def create_adset(ads, ad_account, campaign_id, name, targeting, optimization_goal,
                 billing_event="IMPRESSIONS", daily_budget=None, lifetime_budget=None,
                 start_time=None, end_time=None, promoted_object=None, destination_type=None):
    params = {"name": name, "campaign_id": campaign_id, "status": "PAUSED",
              "targeting": targeting, "optimization_goal": optimization_goal,
              "billing_event": billing_event,
              "daily_budget": ads.to_minor(ad_account, daily_budget),
              "lifetime_budget": ads.to_minor(ad_account, lifetime_budget),
              "start_time": start_time, "end_time": end_time,
              "promoted_object": promoted_object, "destination_type": destination_type}
    if daily_budget or lifetime_budget:
        params["bid_strategy"] = "LOWEST_COST_WITHOUT_CAP"
    return ads.call("POST", "%s/adsets" % act(ad_account), ad_account, params)


def upload_image(ads, ad_account, path=None, url=None):
    if path:
        with open(os.path.expanduser(path), "rb") as f:
            raw = f.read()
        name = os.path.basename(path)
    else:
        req = urllib.request.Request(url, headers={"User-Agent": "meta-organic-mcp"})
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read()
        name = url.rsplit("/", 1)[-1].split("?")[0] or "image.jpg"
    r = ads.call("POST", "%s/adimages" % act(ad_account), ad_account,
                 {"bytes": base64.b64encode(raw).decode(), "name": name})
    imgs = r.get("images", {})
    first = next(iter(imgs.values()), {})
    return {"image_hash": first.get("hash"), "name": name, "url": first.get("url")}


def create_creative(ads, ad_account, name, page_id=None, object_story_id=None,
                    instagram_user_id=None, source_instagram_media_id=None, link=None,
                    message=None, headline=None, description=None, image_hash=None,
                    picture=None, call_to_action=None):
    params = {"name": name}
    if object_story_id:
        params["object_story_id"] = object_story_id
    elif source_instagram_media_id:
        params["source_instagram_media_id"] = source_instagram_media_id
        params["instagram_user_id"] = instagram_user_id
        if page_id:
            params["object_story_spec"] = {"page_id": page_id}
    else:
        if not (page_id and link):
            raise GraphError("New creative needs page_id and link (or object_story_id / "
                             "source_instagram_media_id to promote an existing post).")
        ld = {"link": link, "message": message, "name": headline, "description": description,
              "image_hash": image_hash, "picture": None if image_hash else picture}
        if call_to_action:
            ld["call_to_action"] = {"type": call_to_action, "value": {"link": link}}
        spec = {"page_id": page_id, "link_data": {k: v for k, v in ld.items() if v}}
        if instagram_user_id:
            spec["instagram_user_id"] = instagram_user_id
        params["object_story_spec"] = spec
    return ads.call("POST", "%s/adcreatives" % act(ad_account), ad_account, params)


def create_ad(ads, ad_account, adset_id, creative_id, name):
    return ads.call("POST", "%s/ads" % act(ad_account), ad_account,
                    {"name": name, "adset_id": adset_id, "status": "PAUSED",
                     "creative": {"creative_id": creative_id}})


def update(ads, ad_account, obj_id, changes):
    return ads.call("POST", obj_id, ad_account, changes)


def delete(ads, ad_account, obj_id):
    return ads.call("DELETE", obj_id, ad_account)
