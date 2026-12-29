"""
linkedin_graph: small, dependency-free client for LinkedIn ORGANIC content on a
PERSONAL profile ("Share on LinkedIn" product, Posts API) over LinkedIn's REST API.

Used by the MCP server (server.py) and reusable by other scripts
(e.g. a scheduler): import linkedin_graph; idn = linkedin_graph.Identities.load().

Python 3.9+, standard library only.

Configuration (environment variables, or a tokens file named by
LINKEDIN_TOKENS_FILE; real environment variables win over the file):
  LINKEDIN_API_VERSION             e.g. 202411 (default below; LinkedIn-Version header,
                                    LinkedIn uses YYYYMM version strings)
  LINKEDIN_ACCESS_TOKEN_<KEY>       3-legged member access token; <KEY> is any short name
  LINKEDIN_PERSON_URN_<KEY>         optional; discovered from the token (userinfo) if absent
  LINKEDIN_CLIENT_ID_<KEY>          optional; app client id, only needed for token introspection
  LINKEDIN_CLIENT_SECRET_<KEY>      optional; app client secret, only needed for introspection
  LINKEDIN_DEFAULT_ACCOUNT          optional default <KEY> (lowercase ok)

Security: the access token travels only in the Authorization header, never in
URLs, never in return values, and is scrubbed from any error text.

STATUS: partly verified on one real account, 12.2026 (see
instructions-library/linkedin/, status lines in each module). Test carefully
with selftest.py before relying on this.

Honesty / known limits (see instructions-library/linkedin/62-limits-and-api-changes.md):
- LinkedIn's Posts API has NO draft/unpublished state and NO scheduling: a post
  either does not exist yet, or is PUBLISHED and visible immediately once
  created. "Dry run" in server.py means nothing is sent to LinkedIn at all; it
  does NOT create a hidden preview the way the Meta connector's unpublished
  Facebook post does.
- Listing your own past posts and reading post/profile analytics need
  LinkedIn's Community Management API, which is partner-gated (apply and wait
  for approval; not self-serve). This connector does not implement them.
- Access tokens from the self-serve "Share on LinkedIn" product last about 60
  days and are not silently refreshed by this connector; expect to redo the
  OAuth step (module 11) periodically unless LinkedIn has approved
  "Programmatic Refresh Tokens" for your app.
"""
import json
import mimetypes
import os
import re
import urllib.error
import urllib.parse
import urllib.request

# Перевірено вручну 29.12.2026: 202611 активна (LinkedIn знімає кожну версію
# з підтримки приблизно за рік — якщо запити почнуть повертати HTTP 426
# "Requested version ... is not active", онови це значення, див. модуль 62).
DEFAULT_VERSION = "202611"
API_BASE = os.environ.get("LINKEDIN_API_BASE", "https://api.linkedin.com")
USERINFO_URL = "https://api.linkedin.com/v2/userinfo"
INTROSPECT_URL = "https://www.linkedin.com/oauth/v2/introspectToken"
MAX_IMAGE_BYTES = 20 * 1024 * 1024  # LinkedIn's documented image upload limit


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
    path = tokens_file or os.environ.get("LINKEDIN_TOKENS_FILE", "")
    path = os.path.expanduser(path) if path else ""
    cfg = load_env_file(path)
    for k, v in os.environ.items():
        if k.startswith("LINKEDIN_"):
            cfg[k] = v
    return cfg


def _header(headers, name):
    name = name.lower()
    for k, v in (headers or {}).items():
        if k.lower() == name:
            return v
    return None


class Rest:
    """Raw LinkedIn REST/OpenID calls. Knows nothing about identities."""

    def __init__(self, version=None, base=None, secrets=()):
        self.version = version or DEFAULT_VERSION
        self.base = (base or API_BASE).rstrip("/")
        self._secrets = [s for s in secrets if s]

    def scrub(self, text):
        text = str(text)
        for s in self._secrets:
            text = text.replace(s, "***")
        text = re.sub(r"(Bearer\s+)[^\s\"']+", r"\1***", text)
        return re.sub(r"(access_token=|client_secret=)[^&\s\"']+", r"\1***", text)

    def call(self, method, path, token, body=None, params=None, extra_headers=None,
             raw_body=None, content_type=None, timeout=60, full_url=None,
             versioned=True):
        url = full_url or ("%s/%s" % (self.base, path.lstrip("/")))
        if params:
            clean = {k: v for k, v in params.items() if v is not None}
            if clean:
                url += ("&" if "?" in url else "?") + urllib.parse.urlencode(clean)
        headers = {}
        if token:
            headers["Authorization"] = "Bearer " + token
        if versioned:
            headers["LinkedIn-Version"] = self.version
            headers["X-Restli-Protocol-Version"] = "2.0.0"
        if extra_headers:
            headers.update(extra_headers)
        data = None
        if raw_body is not None:
            data = raw_body
            if content_type:
                headers["Content-Type"] = content_type
        elif body is not None:
            data = json.dumps(body).encode()
            headers["Content-Type"] = "application/json"
        req = urllib.request.Request(url, data=data, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read()
                out = {"_status": resp.status, "_headers": dict(resp.headers.items())}
                if raw:
                    try:
                        parsed = json.loads(raw.decode())
                        if isinstance(parsed, dict):
                            out.update(parsed)
                        else:
                            out["_raw"] = parsed
                    except ValueError:
                        out["_raw"] = raw[:500]
                return out
        except urllib.error.HTTPError as e:
            raw = e.read().decode(errors="replace")
            try:
                err = json.loads(raw)
                msg = "%s (status %s%s)" % (
                    err.get("message", raw[:300]), e.code,
                    ", serviceErrorCode %s" % err["serviceErrorCode"] if err.get("serviceErrorCode") else "")
            except ValueError:
                msg = "HTTP %s: %s" % (e.code, raw[:300])
            raise GraphError(self.scrub(msg))
        except urllib.error.URLError as e:
            raise GraphError(self.scrub("network error: %s" % e.reason))


class Identity:
    def __init__(self, key, token, client_id=None, client_secret=None, urn=None):
        self.key = key
        self.token = token
        self.client_id = client_id
        self.client_secret = client_secret
        self.urn = urn
        self.name = None

    def public(self):
        return {"account": self.key, "person_urn": self.urn, "name": self.name}


class Identities:
    """All configured LinkedIn member identities. Never exposes tokens."""

    def __init__(self, cfg):
        self.cfg = cfg
        secrets = [v for k, v in cfg.items()
                   if ("TOKEN" in k or "SECRET" in k) and k != "LINKEDIN_TOKENS_FILE"]
        self.rest = Rest(cfg.get("LINKEDIN_API_VERSION"), cfg.get("LINKEDIN_API_BASE"), secrets)
        self.items = {}
        for k, v in cfg.items():
            m = re.match(r"^LINKEDIN_ACCESS_TOKEN_(\w+)$", k)
            if m and v:
                key = m.group(1).lower()
                self.items[key] = Identity(
                    key, v,
                    cfg.get("LINKEDIN_CLIENT_ID_" + m.group(1)),
                    cfg.get("LINKEDIN_CLIENT_SECRET_" + m.group(1)),
                    cfg.get("LINKEDIN_PERSON_URN_" + m.group(1)))
        self.default = (cfg.get("LINKEDIN_DEFAULT_ACCOUNT") or "").lower() or None

    @classmethod
    def load(cls, tokens_file=None):
        return cls(load_config(tokens_file))

    def get(self, key=None, resolve=True):
        if not self.items:
            raise GraphError("No accounts configured: set LINKEDIN_TOKENS_FILE or "
                             "LINKEDIN_ACCESS_TOKEN_<KEY>.")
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
        if resolve and not a.urn:
            self.resolve(a)
        return a

    def resolve(self, a):
        try:
            info = self.rest.call("GET", None, a.token, full_url=USERINFO_URL, versioned=False)
            a.urn = a.urn or ("urn:li:person:%s" % info["sub"])
            a.name = info.get("name")
        except GraphError as e:
            a.name = "ERROR: %s" % e

    def call(self, method, path, a, **kw):
        return self.rest.call(method, path, a.token, **kw)


# ------------------------------------------------------------------ reads

def userinfo(idents, a):
    """OpenID Connect userinfo: sub (person id), name, email, picture. Needs the
    'openid'/'profile' scopes. This is how the person's urn:li:person:<sub> is found."""
    return idents.rest.call("GET", None, a.token, full_url=USERINFO_URL, versioned=False)


def introspect_token(idents, a):
    """Token validity/expiry/scope. Needs the app's client id + secret (not the
    member's password) because LinkedIn's introspection endpoint is app-authenticated."""
    if not (a.client_id and a.client_secret):
        raise GraphError(
            "Need LINKEDIN_CLIENT_ID_%s and LINKEDIN_CLIENT_SECRET_%s in the tokens file "
            "to introspect (these are the developer app's credentials, not a password)."
            % (a.key.upper(), a.key.upper()))
    body = urllib.parse.urlencode({
        "token": a.token, "client_id": a.client_id, "client_secret": a.client_secret}).encode()
    req = urllib.request.Request(
        INTROSPECT_URL, data=body, method="POST",
        headers={"Content-Type": "application/x-www-form-urlencoded"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        raise GraphError(idents.rest.scrub(
            "introspect failed: HTTP %s %s" % (e.code, e.read().decode(errors="replace")[:300])))
    except urllib.error.URLError as e:
        raise GraphError(idents.rest.scrub("network error: %s" % e.reason))


def get_post(idents, a, post_urn):
    return idents.call("GET", "/rest/posts/%s" % urllib.parse.quote(post_urn, safe=""), a)


def image_status(idents, a, image_urn):
    r = idents.call("GET", "/rest/images/%s" % urllib.parse.quote(image_urn, safe=""), a)
    return r.get("status")


# ------------------------------------------------------------------ writes
# These functions DO write (or, for create_post/delete_post, DO publish/delete
# publicly visible content with no hidden/draft state). Confirmation logic
# lives in the caller (server.py) exactly like the Meta connector.

def _distribution():
    return {"feedDistribution": "MAIN_FEED", "targetEntities": [], "thirdPartyDistributionChannels": []}


def create_post(idents, a, commentary, visibility="PUBLIC", link_url=None, link_title=None,
                link_description=None, image_asset_urn=None, image_alt=None):
    """Publishes immediately. LinkedIn's Posts API has no draft/unpublished state:
    there is nothing to create here that stays hidden, unlike the Meta connector."""
    if not commentary:
        raise GraphError("Need commentary (post text).")
    body = {"author": a.urn, "commentary": commentary, "visibility": visibility,
            "distribution": _distribution(), "lifecycleState": "PUBLISHED",
            "isReshareDisabledByAuthor": False}
    if image_asset_urn:
        media = {"id": image_asset_urn}
        if image_alt:
            media["altText"] = image_alt
        body["content"] = {"media": media}
    elif link_url:
        article = {"source": link_url}
        if link_title:
            article["title"] = link_title
        if link_description:
            article["description"] = link_description
        body["content"] = {"article": article}
    r = idents.call("POST", "/rest/posts", a, body=body)
    post_id = _header(r.get("_headers"), "x-restli-id")
    if not post_id:
        location = _header(r.get("_headers"), "location") or ""
        post_id = location.rsplit("/", 1)[-1] or None
    return {"id": post_id}


def delete_post(idents, a, post_urn):
    """Cannot be undone. Unlike Facebook, there is no 'unpublished' state to fall
    back to first: the post was public from the moment create_post succeeded."""
    idents.call("DELETE", "/rest/posts/%s" % urllib.parse.quote(post_urn, safe=""), a)
    return {"id": post_urn, "deleted": True}


def register_image_upload(idents, a):
    body = {"initializeUploadRequest": {"owner": a.urn}}
    r = idents.call("POST", "/rest/images?action=initializeUpload", a, body=body)
    val = r.get("value", {})
    if not val.get("uploadUrl") or not val.get("image"):
        raise GraphError("LinkedIn did not return an uploadUrl/image urn.")
    return {"upload_url": val["uploadUrl"], "image_urn": val["image"]}


def upload_image_bytes(idents, a, upload_url, data, content_type="application/octet-stream"):
    idents.rest.call("PUT", None, a.token, full_url=upload_url, raw_body=data,
                     content_type=content_type, versioned=False)


def upload_image_from_path(idents, a, path):
    path = os.path.expanduser(path or "")
    if not os.path.isfile(path):
        raise GraphError("File not found: %s" % path)
    size = os.path.getsize(path)
    if not 0 < size < MAX_IMAGE_BYTES:
        raise GraphError("Image must be smaller than 20 MB (got %d bytes)." % size)
    ctype = mimetypes.guess_type(path)[0] or "image/jpeg"
    reg = register_image_upload(idents, a)
    with open(path, "rb") as f:
        upload_image_bytes(idents, a, reg["upload_url"], f.read(), ctype)
    return reg["image_urn"]


def upload_image_from_url(idents, a, url):
    try:
        with urllib.request.urlopen(url, timeout=60) as resp:
            data = resp.read()
            ctype = resp.headers.get("Content-Type", "image/jpeg")
    except urllib.error.HTTPError as e:
        raise GraphError("Could not download image_url: HTTP %s" % e.code)
    except urllib.error.URLError as e:
        raise GraphError("Could not download image_url: %s" % e.reason)
    if len(data) > MAX_IMAGE_BYTES:
        raise GraphError("Image must be smaller than 20 MB.")
    reg = register_image_upload(idents, a)
    upload_image_bytes(idents, a, reg["upload_url"], data, ctype)
    return reg["image_urn"]
