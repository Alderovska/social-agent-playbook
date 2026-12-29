"""
meta_graph: small, dependency-free client for Meta ORGANIC content
(Facebook Pages + Instagram professional accounts) over the Graph API.

Used by the MCP server (server.py) and reusable by other scripts
(e.g. a scheduler): import meta_graph; acc = meta_graph.Accounts.load().

Python 3.9+, standard library only.

Configuration (environment variables, or a tokens file named by
META_TOKENS_FILE; real environment variables win over the file):
  META_GRAPH_VERSION          e.g. v27.0 (default below)
  META_PAGE_TOKEN_<KEY>       Page access token; <KEY> is any short name
  META_PAGE_ID_<KEY>          optional; discovered from the token if absent
  META_IG_USER_ID_<KEY>       optional; discovered from the Page if absent
  META_DEFAULT_ACCOUNT        optional default <KEY> (lowercase ok)
  META_USER_TOKEN             optional; only used to list Pages (never returned)

Security: tokens travel only in the Authorization header, never in URLs,
never in return values, and are scrubbed from any error text.
"""
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

DEFAULT_VERSION = "v27.0"
GRAPH_BASE = os.environ.get("META_GRAPH_BASE", "https://graph.facebook.com")

# Insights metrics that work (page_impressions* were switched off by Meta).
PAGE_METRICS = ["page_media_view", "page_total_media_view_unique", "page_views_total",
                "page_post_engagements", "page_follows", "page_daily_follows_unique"]
FB_POST_METRICS = ["post_media_view", "post_total_media_view_unique", "post_clicks",
                   "post_reactions_by_type_total"]
IG_ACCOUNT_METRICS = ["reach", "views", "accounts_engaged", "total_interactions",
                      "profile_links_taps"]
IG_MEDIA_METRICS = ["reach", "views", "likes", "comments", "saved", "shares",
                    "total_interactions"]


class GraphError(Exception):
    pass


# ------------------------------------------------------------------ config

def load_env_file(path):
    data = {}
    if not path or not os.path.exists(path):
        return data
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            if line.startswith("export "):
                line = line[7:]
            k, v = line.split("=", 1)
            data[k.strip()] = v.strip().strip('"').strip("'")
    return data


def load_config(tokens_file=None):
    path = tokens_file or os.environ.get("META_TOKENS_FILE", "")
    path = os.path.expanduser(path) if path else ""
    cfg = load_env_file(path)
    for k, v in os.environ.items():
        if k.startswith("META_"):
            cfg[k] = v
    return cfg


class Graph:
    """Raw Graph API calls. Knows nothing about accounts."""

    def __init__(self, version=None, base=None, secrets=()):
        self.version = version or DEFAULT_VERSION
        self.base = (base or GRAPH_BASE).rstrip("/")
        self._secrets = [s for s in secrets if s]

    def scrub(self, text):
        text = str(text)
        for s in self._secrets:
            text = text.replace(s, "***")
        return re.sub(r"(access_token=)[^&\s\"']+", r"\1***", text)

    def call(self, method, path, token, params=None, timeout=60):
        params = {k: v for k, v in (params or {}).items() if v is not None}
        for k, v in list(params.items()):
            if isinstance(v, bool):
                params[k] = "true" if v else "false"
            elif isinstance(v, (dict, list)):
                params[k] = json.dumps(v)
        url = "%s/%s/%s" % (self.base, self.version, path.lstrip("/"))
        headers = {"Authorization": "Bearer " + token}
        data = None
        if method in ("GET", "DELETE"):
            if params:
                url += "?" + urllib.parse.urlencode(params)
        else:
            data = urllib.parse.urlencode(params).encode()
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        req = urllib.request.Request(url, data=data, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                body = resp.read().decode() or "{}"
                try:
                    return json.loads(body)
                except ValueError:
                    return {"raw": body[:500]}
        except urllib.error.HTTPError as e:
            raw = e.read().decode(errors="replace")
            try:
                err = json.loads(raw).get("error", {})
                msg = "%s (code %s%s)" % (
                    err.get("message", "?"), err.get("code"),
                    ", subcode %s" % err["error_subcode"] if err.get("error_subcode") else "")
                if err.get("error_user_msg"):
                    msg += ": " + err["error_user_msg"]
            except Exception:
                msg = "HTTP %s" % e.code
            raise GraphError(self.scrub(msg))
        except urllib.error.URLError as e:
            raise GraphError(self.scrub("network error: %s" % e.reason))


class Account:
    def __init__(self, key, token, page_id=None, ig_id=None):
        self.key = key
        self.token = token
        self.page_id = page_id
        self.ig_id = ig_id
        self.page_name = None
        self.ig_username = None

    def public(self):
        return {"account": self.key, "page_id": self.page_id, "page_name": self.page_name,
                "ig_user_id": self.ig_id, "ig_username": self.ig_username}


class Accounts:
    """All configured Pages (+ linked Instagram). Never exposes tokens."""

    def __init__(self, cfg):
        self.cfg = cfg
        secrets = [v for k, v in cfg.items() if "TOKEN" in k and k != "META_TOKENS_FILE"]
        self.graph = Graph(cfg.get("META_GRAPH_VERSION"), cfg.get("META_GRAPH_BASE"), secrets)
        self.items = {}
        for k, v in cfg.items():
            m = re.match(r"^META_PAGE_TOKEN_(\w+)$", k)
            if m and v:
                key = m.group(1).lower()
                self.items[key] = Account(key, v, cfg.get("META_PAGE_ID_" + m.group(1)),
                                          cfg.get("META_IG_USER_ID_" + m.group(1)))
        self.default = (cfg.get("META_DEFAULT_ACCOUNT") or "").lower() or None
        self._resolved = False

    @classmethod
    def load(cls, tokens_file=None):
        return cls(load_config(tokens_file))

    def resolve(self, force=False):
        """Fill missing page ids/names and IG ids/usernames from the API."""
        if self._resolved and not force:
            return
        for a in self.items.values():
            try:
                r = self.graph.call("GET", a.page_id or "me", a.token,
                                    {"fields": "id,name,instagram_business_account{id,username}"})
                a.page_id = a.page_id or r.get("id")
                a.page_name = r.get("name")
                iga = r.get("instagram_business_account") or {}
                a.ig_id = a.ig_id or iga.get("id")
                if iga.get("id") == a.ig_id:
                    a.ig_username = iga.get("username")
            except GraphError as e:
                a.page_name = "ERROR: %s" % e
        self._resolved = True

    def get(self, key=None):
        if not self.items:
            raise GraphError("No accounts configured: set META_TOKENS_FILE or META_PAGE_TOKEN_<KEY>.")
        key = (key or self.default or "").lower()
        if not key:
            if len(self.items) == 1:
                key = next(iter(self.items))
            else:
                raise GraphError("Several accounts configured, pass account: one of %s"
                                 % ", ".join(sorted(self.items)))
        if key not in self.items:
            raise GraphError("Unknown account '%s'. Known: %s" % (key, ", ".join(sorted(self.items))))
        a = self.items[key]
        if not a.page_id or a.ig_id is None:
            self.resolve()
        return a

    def ig(self, key=None):
        a = self.get(key)
        if not a.ig_id:
            raise GraphError("Account '%s' has no linked Instagram professional account." % a.key)
        return a

    def call(self, method, path, account, params=None):
        return self.graph.call(method, path, account.token, params)


# ------------------------------------------------------------------ helpers

def to_unix(value):
    """Accept unix seconds or ISO-8601 (with timezone, or treated as UTC)."""
    if value is None or value == "":
        return None
    if isinstance(value, (int, float)) or str(value).isdigit():
        return int(value)
    s = str(value).strip().replace("Z", "+00:00")
    dt = datetime.fromisoformat(s)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return int(dt.timestamp())


def iso(ts):
    return datetime.fromtimestamp(int(ts), tz=timezone.utc).isoformat()


# ------------------------------------------------------------------ reads

def list_fb_posts(acc, a, limit=10):
    r = acc.call("GET", "%s/posts" % a.page_id, a, {
        "fields": "id,created_time,message,permalink_url,is_published,"
                  "comments.summary(true).limit(0),reactions.summary(true).limit(0),shares",
        "limit": limit})
    return r.get("data", [])


def list_fb_scheduled(acc, a, limit=20):
    r = acc.call("GET", "%s/scheduled_posts" % a.page_id, a, {
        "fields": "id,created_time,message,scheduled_publish_time", "limit": limit})
    return r.get("data", [])


def list_ig_media(acc, a, limit=10):
    r = acc.call("GET", "%s/media" % a.ig_id, a, {
        "fields": "id,timestamp,media_type,caption,permalink,like_count,comments_count",
        "limit": limit})
    return r.get("data", [])


def get_object(acc, a, obj_id, fields=None):
    return acc.call("GET", obj_id, a, {"fields": fields} if fields else None)


def fb_comments(acc, a, post_id, limit=50):
    r = acc.call("GET", "%s/comments" % post_id, a, {
        "fields": "id,from,message,created_time,is_hidden,comment_count,"
                  "comments{id,from,message,created_time}", "limit": limit,
        "filter": "toplevel"})
    return r.get("data", [])


def ig_comments(acc, a, media_id, limit=50):
    r = acc.call("GET", "%s/comments" % media_id, a, {
        "fields": "id,username,text,timestamp,hidden,like_count,replies{id,username,text,timestamp}",
        "limit": limit})
    return r.get("data", [])


def page_insights(acc, a, metrics=None, period="day", since=None, until=None, date_preset=None):
    params = {"metric": ",".join(metrics or PAGE_METRICS), "period": period}
    if since or until:
        params.update({"since": to_unix(since), "until": to_unix(until)})
    else:
        params["date_preset"] = date_preset or "last_28d"
    return acc.call("GET", "%s/insights" % a.page_id, a, params).get("data", [])


def ig_account_insights(acc, a, metrics=None, since=None, until=None, days=28):
    until_ts = to_unix(until) or int(time.time())
    since_ts = to_unix(since) or until_ts - int(days) * 86400
    if until_ts - since_ts > 30 * 86400:
        raise GraphError("Instagram account insights allow at most 30 days per request.")
    r = acc.call("GET", "%s/insights" % a.ig_id, a, {
        "metric": ",".join(metrics or IG_ACCOUNT_METRICS), "period": "day",
        "metric_type": "total_value", "since": since_ts, "until": until_ts})
    prof = acc.call("GET", a.ig_id, a, {"fields": "username,followers_count,media_count"})
    return {"profile": prof, "since": iso(since_ts), "until": iso(until_ts),
            "metrics": r.get("data", [])}


def object_insights(acc, a, obj_id, platform, metrics=None):
    default = FB_POST_METRICS if platform == "facebook" else IG_MEDIA_METRICS
    return acc.call("GET", "%s/insights" % obj_id, a,
                    {"metric": ",".join(metrics or default)}).get("data", [])


def token_status(acc, a):
    r = acc.call("GET", "debug_token", a, {"input_token": a.token}).get("data", {})
    out = {"type": r.get("type"), "app": r.get("application"), "valid": r.get("is_valid"),
           "scopes": r.get("scopes")}
    for k in ("expires_at", "data_access_expires_at"):
        v = r.get(k)
        out[k] = "never" if v == 0 else (iso(v) if v else None)
    return out


def ig_publishing_limit(acc, a):
    r = acc.call("GET", "%s/content_publishing_limit" % a.ig_id, a, {"fields": "quota_usage,config"})
    return (r.get("data") or [{}])[0]


# ------------------------------------------------------------------ writes
# These functions DO write. Confirmation logic lives in the caller (server.py).

def fb_create_post(acc, a, message=None, image_url=None, link=None,
                   published=True, scheduled_time=None):
    """Text/link post (feed) or single-photo post (photos).
    published=False and no scheduled_time -> hidden unpublished post.
    scheduled_time -> scheduled post (10 min .. 30 days ahead)."""
    params = {"published": bool(published)}
    if scheduled_time is not None:
        ts = to_unix(scheduled_time)
        now = int(time.time())
        if ts < now + 600 or ts > now + 30 * 86400:
            raise GraphError("scheduled_time must be between 10 minutes and 30 days from now.")
        params.update({"published": False, "scheduled_publish_time": ts})
    if image_url:
        params.update({"url": image_url, "caption": message})
        r = acc.call("POST", "%s/photos" % a.page_id, a, params)
        return {"id": r.get("post_id") or r.get("id"), "photo_id": r.get("id")}
    if not message and not link:
        raise GraphError("Need message, link or image_url.")
    params.update({"message": message, "link": link})
    r = acc.call("POST", "%s/feed" % a.page_id, a, params)
    return {"id": r.get("id")}


def fb_create_multi_photo_post(acc, a, image_urls, message=None,
                               published=True, scheduled_time=None):
    """Facebook post with 2+ photos (shown as a gallery). Photos are uploaded hidden
    first, then attached to one feed post with the same published/schedule rules."""
    urls = [u for u in (image_urls or []) if u]
    if len(urls) < 2:
        raise GraphError("A multi-photo post needs at least 2 image_urls.")
    params = {"published": bool(published)}
    if scheduled_time is not None:
        ts = to_unix(scheduled_time)
        now = int(time.time())
        if ts < now + 600 or ts > now + 30 * 86400:
            raise GraphError("scheduled_time must be between 10 minutes and 30 days from now.")
        params.update({"published": False, "scheduled_publish_time": ts})
    photo_ids = []
    for u in urls:
        ph = {"url": u, "published": False}
        if scheduled_time is not None or not published:
            ph["temporary"] = True
        photo_ids.append(acc.call("POST", "%s/photos" % a.page_id, a, ph).get("id"))
    for i, pid in enumerate(photo_ids):
        params["attached_media[%d]" % i] = {"media_fbid": pid}
    params["message"] = message
    r = acc.call("POST", "%s/feed" % a.page_id, a, params)
    return {"id": r.get("id"), "photo_ids": photo_ids}


def fb_delete(acc, a, obj_id):
    return acc.call("DELETE", obj_id, a)


def ig_create_container(acc, a, media_url, caption=None, media_type="IMAGE",
                        wait_seconds=60):
    """Creates an IG media container (NOT visible to anyone; expires in 24 h)."""
    media_type = (media_type or "IMAGE").upper()
    params = {"caption": caption}
    if media_type == "IMAGE":
        params["image_url"] = media_url
    elif media_type in ("REELS", "VIDEO"):
        params.update({"video_url": media_url, "media_type": "REELS"})
    elif media_type == "STORIES":
        key = "video_url" if re.search(r"\.(mp4|mov)(\?|$)", media_url, re.I) else "image_url"
        params.update({key: media_url, "media_type": "STORIES"})
        params.pop("caption", None)
    else:
        raise GraphError("media_type must be IMAGE, REELS or STORIES.")
    r = acc.call("POST", "%s/media" % a.ig_id, a, params)
    cid = r.get("id")
    status = ig_container_status(acc, a, cid, wait_seconds)
    return {"container_id": cid, "status_code": status}


def _is_video(url):
    return bool(re.search(r"\.(mp4|mov)(\?|$)", url or "", re.I))


def ig_create_carousel_container(acc, a, media_urls, caption=None, wait_seconds=120):
    """Carousel: 2-10 child containers (images or videos) + one CAROUSEL parent.
    Nothing is visible until the parent is published. Containers expire in 24 h."""
    urls = [u for u in (media_urls or []) if u]
    if not 2 <= len(urls) <= 10:
        raise GraphError("A carousel needs 2 to 10 media_urls.")
    children = []
    for u in urls:
        params = {"is_carousel_item": True}
        if _is_local(u):
            params["media_type"] = "VIDEO"
            cid = _upload_local_video(acc, a, u, params)
            st = ig_container_status(acc, a, cid, wait_seconds)
            if st != "FINISHED":
                raise GraphError("Carousel item %s (%s) status is %s, not FINISHED." % (len(children) + 1, u[:80], st))
            children.append(cid)
            continue
        if _is_video(u):
            params.update({"video_url": u, "media_type": "VIDEO"})
        else:
            params["image_url"] = u
        cid = acc.call("POST", "%s/media" % a.ig_id, a, params).get("id")
        st = ig_container_status(acc, a, cid, wait_seconds)
        if st != "FINISHED":
            raise GraphError("Carousel item %s (%s) status is %s, not FINISHED." % (len(children) + 1, u[:80], st))
        children.append(cid)
    r = acc.call("POST", "%s/media" % a.ig_id, a,
                 {"media_type": "CAROUSEL", "children": ",".join(children), "caption": caption})
    pid = r.get("id")
    return {"container_id": pid, "status_code": ig_container_status(acc, a, pid, wait_seconds),
            "children": children}


def ig_create_carousel(acc, a, media_urls, caption=None, wait_seconds=90):
    """Carousel of 2-10 images/videos (NOT visible; expires in 24 h)."""
    return ig_create_carousel_container(acc, a, media_urls, caption, wait_seconds)


def _upload_local_video(acc, a, path, params):
    """Create a resumable video container with params and upload the local file. Returns id."""
    path = os.path.expanduser(path or "")
    if not os.path.isfile(path):
        raise GraphError("File not found: %s" % path)
    if not re.search(r"\.(mp4|mov)$", path, re.I):
        raise GraphError("media_file must be an .mp4 or .mov video.")
    size = os.path.getsize(path)
    if not 0 < size < 1024 ** 3:
        raise GraphError("Video must be smaller than 1 GB (got %d bytes)." % size)
    r = acc.call("POST", "%s/media" % a.ig_id, a, dict(params, upload_type="resumable"))
    cid = r.get("id")
    if not cid:
        raise GraphError("Instagram did not return a container id.")
    uri = r.get("uri") or "https://rupload.facebook.com/ig-api-upload/%s/%s" % (acc.graph.version, cid)
    with open(path, "rb") as f:
        data = f.read()
    req = urllib.request.Request(uri, data=data, method="POST", headers={
        "Authorization": "OAuth " + a.token, "offset": "0", "file_size": str(size),
        "Content-Type": "application/octet-stream"})
    try:
        with urllib.request.urlopen(req, timeout=600) as resp:
            body = resp.read().decode(errors="replace")
    except urllib.error.HTTPError as e:
        raise GraphError(acc.graph.scrub("Upload failed: HTTP %s %s" % (e.code, e.read().decode(errors="replace")[:300])))
    except urllib.error.URLError as e:
        raise GraphError(acc.graph.scrub("Upload network error: %s" % e.reason))
    try:
        ok = json.loads(body).get("success", True)
    except ValueError:
        ok = True
    if ok is False:
        raise GraphError(acc.graph.scrub("Upload rejected: %s" % body[:300]))
    return cid


def _is_local(u):
    return not re.match(r"https?://", u or "", re.I)


def ig_create_reel_from_file(acc, a, path, caption=None, wait_seconds=180):
    """Reel from a LOCAL video file (resumable upload, no public URL needed).
    Creates the container only (NOT visible; expires in 24 h)."""
    cid = _upload_local_video(acc, a, path, {"media_type": "REELS", "caption": caption})
    return {"container_id": cid, "status_code": ig_container_status(acc, a, cid, wait_seconds)}


def ig_container_status(acc, a, container_id, wait_seconds=0):
    deadline = time.time() + max(0, wait_seconds)
    while True:
        st = acc.call("GET", container_id, a, {"fields": "status_code"}).get("status_code")
        if st in ("FINISHED", "ERROR", "EXPIRED", "PUBLISHED") or time.time() >= deadline:
            return st
        time.sleep(3)


def ig_publish_container(acc, a, container_id):
    """Publishes a FINISHED container. PUBLIC and cannot be deleted via API."""
    st = ig_container_status(acc, a, container_id, 120)
    if st != "FINISHED":
        raise GraphError("Container status is %s, not FINISHED." % st)
    r = acc.call("POST", "%s/media_publish" % a.ig_id, a, {"creation_id": container_id})
    mid = r.get("id")
    link = None
    try:
        link = acc.call("GET", mid, a, {"fields": "permalink"}).get("permalink")
    except GraphError:
        pass
    return {"id": mid, "permalink": link}


def reply_comment(acc, a, platform, comment_id, message):
    path = "%s/comments" % comment_id if platform == "facebook" else "%s/replies" % comment_id
    return acc.call("POST", path, a, {"message": message})


def hide_comment(acc, a, platform, comment_id, hide=True):
    key = "is_hidden" if platform == "facebook" else "hide"
    return acc.call("POST", comment_id, a, {key: bool(hide)})
