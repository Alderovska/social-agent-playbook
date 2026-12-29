#!/usr/bin/env python3
"""
Autopost: publishes approved rows of a content calendar (CSV)
to Facebook Pages and Instagram via the Meta Graph API.

Runs from a timer (launchd every 5 minutes). Only stdlib, Python 3.9+.

Commands:
  run                 publish due rows (respects MODE in settings.env)
  run --dry-run       show what would be published, change nothing
  check               validate the calendar and test token read access
  test ROW_ID         safe end-to-end test of one row: FB as an UNPUBLISHED
                      post (deleted right after), IG as a container only
                      (never published). Calendar is not changed.
  list                show the calendar with statuses
  review [ROW_ID]     recommendations by Meta monetization/reach rules
                      (rules/content-rules.json); warns, never blocks

Options:
  --now "YYYY-MM-DD HH:MM"   pretend the current local time is this (dry-run testing)

Tokens are read from the tokens file and never printed or logged.
"""
import csv
import fcntl
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
SETTINGS_FILE = os.path.join(HERE, "settings.env")

COLUMNS = ["id", "publish_at", "platforms", "text", "image_url",
           "status", "result", "published_at", "note", "image_ig"]
# image_url / image_ig: a public https:// link OR a local file name in images/
# image_ig (optional) overrides the picture for Instagram, e.g. a 4:5 crop.
IMAGES_DIR = os.path.join(HERE, "images")

# Status values in the calendar
DRAFT, APPROVED, PUBLISHED, PARTIAL, ERROR, MISSED = (
    "draft", "approved", "published", "partial", "error", "missed")


# ---------------------------------------------------------------- settings

def load_env_file(path):
    data = {}
    if not os.path.exists(path):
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


def settings():
    s = {
        "MODE": "dry-run",
        "CALENDAR": os.path.join(HERE, "calendar.csv"),
        "TOKENS_FILE": os.path.expanduser("~/.config/meta/meta-tokens.env"),
        "TIMEZONE": "Europe/Kyiv",
        "MAX_LATE_MINUTES": "180",
        "NOTIFY": "1",
        "GRAPH_BASE": "https://graph.facebook.com",
    }
    s.update(load_env_file(SETTINGS_FILE))
    for k in ("CALENDAR", "TOKENS_FILE"):
        s[k] = os.path.expanduser(s[k])
        if not os.path.isabs(s[k]):
            s[k] = os.path.join(HERE, s[k])
    return s


# Platform keys used in the "platforms" column -> how to find id and token.
# Ids come from the tokens file (META_PAGE_ID_* / META_IG_USER_ID_*).
PLATFORMS = {
    "fb_brand": {"kind": "fb", "id_var": "META_PAGE_ID_BRAND",
                      "id_default": "",
                      "token_var": "META_PAGE_TOKEN_BRAND"},
    "fb_blog": {"kind": "fb", "id_var": "META_PAGE_ID_BLOG",
                "id_default": "",
                "token_var": "META_PAGE_TOKEN_BLOG"},
    "ig_brand": {"kind": "ig", "id_var": "META_IG_USER_ID_BRAND",
                      "id_default": "",
                      "token_var": "META_PAGE_TOKEN_BRAND",
                      "host": "fb_brand"},
    "ig_blog": {"kind": "ig", "id_var": "META_IG_USER_ID_BLOG",
                "id_default": None,
                "token_var": "META_PAGE_TOKEN_BLOG",
                "host": "fb_blog"},
}
# "host": the Facebook Page used to give a local picture a temporary public
# link for Instagram (uploaded unpublished, deleted after the IG post).


def is_url(v):
    return v.startswith("https://")


def local_path(v):
    return v if os.path.isabs(v) else os.path.join(IMAGES_DIR, v)


def image_for(row, kind):
    if kind == "ig" and row.get("image_ig"):
        return row["image_ig"]
    return row["image_url"]


# ---------------------------------------------------------------- logging

LOG_PATH = os.path.join(HERE, "logs", "autopost.log")


def log(msg):
    line = "%s %s" % (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), msg)
    print(line)
    try:
        os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except OSError:
        pass


def notify(cfg, title, text):
    if cfg.get("NOTIFY") != "1" or sys.platform != "darwin":
        return
    esc = lambda s: s.replace("\\", "\\\\").replace('"', '\\"')[:200]
    script = 'display notification "%s" with title "%s"' % (esc(text), esc(title))
    try:
        subprocess.run(["osascript", "-e", script], timeout=10,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass


# ---------------------------------------------------------------- calendar

def read_calendar(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for c in COLUMNS:
            r[c] = (r.get(c) or "").strip() if c != "text" else (r.get(c) or "")
        r["status"] = r["status"].lower()
    return rows


def write_calendar(path, rows):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp, path)


def parse_time(value, tz):
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M", "%d.%m.%Y %H:%M"):
        try:
            return datetime.strptime(value.strip(), fmt).replace(tzinfo=tz)
        except ValueError:
            pass
    raise ValueError("bad time '%s' (use YYYY-MM-DD HH:MM)" % value)


def row_platforms(row):
    return [p.strip().lower() for p in row["platforms"].replace(",", ";").split(";") if p.strip()]


def done_map(row):
    """result column: 'fb_brand=123_456; ig_brand=1789' -> dict"""
    out = {}
    for part in row["result"].split(";"):
        if "=" in part:
            k, v = part.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def set_done(row, key, value):
    d = done_map(row)
    d[key] = value
    row["result"] = "; ".join("%s=%s" % kv for kv in d.items())


def validate_row(row, tz):
    problems = []
    try:
        parse_time(row["publish_at"], tz)
    except ValueError as e:
        problems.append(str(e))
    plats = row_platforms(row)
    if not plats:
        problems.append("no platforms")
    for p in plats:
        if p not in PLATFORMS:
            problems.append("unknown platform '%s' (known: %s)" % (p, ", ".join(PLATFORMS)))
        elif PLATFORMS[p]["kind"] == "ig" and not image_for(row, "ig"):
            problems.append("%s needs image_url" % p)
    if not row["text"].strip() and not row["image_url"]:
        problems.append("empty text and no image")
    for col in ("image_url", "image_ig"):
        v = row.get(col, "")
        if v and not is_url(v) and not os.path.isfile(local_path(v)):
            problems.append("%s: file not found in images/: %s" % (col, v))
    if len(row["text"]) > 2200 and any(PLATFORMS.get(p, {}).get("kind") == "ig" for p in plats):
        problems.append("Instagram caption is longer than 2200 characters")
    return problems


# ---------------------------------------------------------------- content review
# Recommendations based on Meta monetization / recommendation rules.
# Rules live in rules/content-rules.json; warnings never block publishing.

RULES_FILE = os.path.join(HERE, "rules", "content-rules.json")


def load_rules():
    try:
        with open(RULES_FILE, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def jpeg_size(path):
    """(width, height) of a JPEG without external libraries, or None"""
    try:
        with open(path, "rb") as f:
            if f.read(2) != b"\xff\xd8":
                return None
            while True:
                b = f.read(1)
                while b and b != b"\xff":
                    b = f.read(1)
                while b == b"\xff":
                    b = f.read(1)
                if not b:
                    return None
                marker = b[0]
                if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
                    continue
                seglen = int.from_bytes(f.read(2), "big")
                if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                    f.read(1)
                    h = int.from_bytes(f.read(2), "big")
                    w = int.from_bytes(f.read(2), "big")
                    return w, h
                f.seek(seglen - 2, 1)
    except OSError:
        return None


def count_emoji(text):
    return sum(1 for ch in text if ord(ch) >= 0x1F300 or 0x2600 <= ord(ch) <= 0x27BF)


def review_row(row, rules, all_rows=()):
    """List of (title, why) recommendations for one row."""
    if not rules:
        return []
    L = rules.get("limits", {})
    text = row["text"]
    low = text.lower()
    plats = row_platforms(row)
    has_ig = any(PLATFORMS.get(p, {}).get("kind") == "ig" for p in plats)
    has_fb = any(PLATFORMS.get(p, {}).get("kind") == "fb" for p in plats)
    out = []

    for chk in rules.get("phrase_checks", []):
        hits = [ph for ph in chk.get("phrases", []) if ph.lower() in low]
        if hits:
            out.append((chk["title"] + " (" + ", ".join(hits[:3]) + ")", chk.get("why", "")))

    tags = [w for w in text.split() if w.startswith("#") and len(w) > 1]
    if has_ig and len(tags) > L.get("ig_hashtags_hard_max", 30):
        out.append(("Instagram: %d хештегів, більше 30 Instagram не прийме" % len(tags), "Ліміт Instagram API."))
    elif has_ig and len(tags) > L.get("ig_hashtags_recommended_max", 5):
        out.append(("Instagram: %d хештегів" % len(tags), "Instagram радить 3-5 доречних хештегів; багато хештегів виглядає як спам."))
    if has_fb and len(tags) > L.get("fb_hashtags_recommended_max", 3):
        out.append(("Facebook: %d хештегів" % len(tags), "Facebook з 2025 знижує охоплення постів із довгим текстом і великою кількістю хештегів."))
    if len(text) > L.get("long_caption_chars", 1500) and len(tags) > L.get("long_caption_hashtags", 5):
        out.append(("Довгий текст + багато хештегів", "Саме це поєднання Meta назвала ознакою спаму (квітень 2025)."))
    if has_ig and len(text) > L.get("ig_caption_max_chars", 2200):
        out.append(("Instagram: текст %d символів, ліміт 2200" % len(text), "Пост в Instagram не вийде."))
    if has_ig and ("http://" in low or "https://" in low or "www." in low):
        out.append(("Instagram: посилання в тексті", "В Instagram посилання в підписі не клікабельні; краще «посилання в профілі»."))

    letters = [c for c in text if c.isalpha()]
    if len(letters) >= L.get("caps_min_letters", 40):
        ratio = sum(1 for c in letters if c.isupper()) / len(letters)
        if ratio > L.get("caps_ratio_max", 0.3):
            out.append(("Багато ВЕЛИКИХ ЛІТЕР (%d%%)" % int(ratio * 100), "Виглядає як крик/клікбейт."))
    if count_emoji(text) > L.get("emoji_max", 15):
        out.append(("Багато емодзі (%d)" % count_emoji(text), "Може виглядати як спам."))

    # repeated text = unoriginal duplicate
    norm = " ".join(low.split())
    for other in all_rows:
        if other is row or other.get("id") == row.get("id"):
            continue
        if norm and " ".join(other["text"].lower().split()) == norm and other["status"] in (PUBLISHED, APPROVED, PARTIAL):
            out.append(("Той самий текст, що в рядку %s" % other["id"],
                        "Дублі власних постів Meta вважає неоригінальним контентом."))
            break

    # images
    for kind, val in (("ig", image_for(row, "ig")), ("fb", image_for(row, "fb"))):
        if not val or is_url(val) or (kind == "ig" and not has_ig) or (kind == "fb" and not has_fb):
            continue
        path = local_path(val)
        size = jpeg_size(path)
        if size:
            w, h = size
            if kind == "ig":
                ar = w / float(h)
                if ar < L.get("ig_aspect_min", 0.8) - 0.01 or ar > L.get("ig_aspect_max", 1.91) + 0.01:
                    out.append(("Instagram: пропорції фото %dx%d" % (w, h),
                                "Для стрічки потрібно від 4:5 до 1.91:1, інакше Instagram відхилить фото. Додайте image_ig з обрізкою 4:5."))
            if w < L.get("image_min_width", 1080):
                out.append(("%s: фото лише %d px завширшки" % (kind.upper(), w),
                            "Низька якість зменшує шанс потрапити в рекомендації; краще від 1080 px."))
        if kind == "ig" and os.path.isfile(path) and os.path.getsize(path) > L.get("ig_image_max_mb", 8) * 1024 * 1024:
            out.append(("Instagram: файл більше 8 МБ", "Instagram може не прийняти фото."))
    return out


# ---------------------------------------------------------------- Graph API

class GraphError(Exception):
    pass


class Graph:
    def __init__(self, cfg, tokens):
        self.base = cfg["GRAPH_BASE"].rstrip("/")
        self.version = tokens.get("META_GRAPH_VERSION", "v27.0")
        self.tokens = tokens

    def call(self, method, path, token, params=None):
        params = dict(params or {})
        params["access_token"] = token
        url = "%s/%s/%s" % (self.base, self.version, path.lstrip("/"))
        body = urllib.parse.urlencode(params).encode()
        if method == "GET":
            req = urllib.request.Request(url + "?" + body.decode(), method="GET")
        else:  # token travels in the body, never in the URL
            req = urllib.request.Request(url, data=body, method=method)
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.loads(resp.read().decode() or "{}")
        except urllib.error.HTTPError as e:
            try:
                err = json.loads(e.read().decode()).get("error", {})
                msg = "%s (code %s%s)" % (err.get("message", "?"), err.get("code"),
                                          ", sub %s" % err["error_subcode"] if err.get("error_subcode") else "")
            except Exception:
                msg = "HTTP %s" % e.code
            raise GraphError(msg)
        except urllib.error.URLError as e:
            raise GraphError("network: %s" % e.reason)

    def upload(self, path, token, file_path, params):
        """multipart POST with a local file as 'source'"""
        boundary = "----autopost%d" % int(time.time() * 1000)
        params = dict(params)
        params["access_token"] = token
        parts = []
        for k, v in params.items():
            parts.append(("--%s\r\nContent-Disposition: form-data; name=\"%s\"\r\n\r\n%s\r\n"
                          % (boundary, k, v)).encode())
        with open(file_path, "rb") as f:
            data = f.read()
        parts.append(("--%s\r\nContent-Disposition: form-data; name=\"source\"; filename=\"%s\"\r\n"
                      "Content-Type: image/jpeg\r\n\r\n" % (boundary, os.path.basename(file_path))).encode()
                     + data + b"\r\n")
        parts.append(("--%s--\r\n" % boundary).encode())
        url = "%s/%s/%s" % (self.base, self.version, path.lstrip("/"))
        req = urllib.request.Request(url, data=b"".join(parts), method="POST",
                                     headers={"Content-Type": "multipart/form-data; boundary=%s" % boundary})
        try:
            with urllib.request.urlopen(req, timeout=180) as resp:
                return json.loads(resp.read().decode() or "{}")
        except urllib.error.HTTPError as e:
            try:
                err = json.loads(e.read().decode()).get("error", {})
                msg = "%s (code %s)" % (err.get("message", "?"), err.get("code"))
            except Exception:
                msg = "HTTP %s" % e.code
            raise GraphError(msg)
        except urllib.error.URLError as e:
            raise GraphError("network: %s" % e.reason)

    def host_local_image(self, host_key, file_path):
        """Upload a local picture to the host Page as an unpublished photo and
        return (public_url, photo_id, token) so Instagram can fetch it."""
        _, page_id, token = self.target(host_key)
        r = self.upload("%s/photos" % page_id, token, file_path,
                        {"published": "false", "temporary": "true"})
        photo_id = r.get("id")
        imgs = self.call("GET", photo_id, token, {"fields": "images"}).get("images") or []
        if not imgs:
            raise GraphError("could not get a link for the uploaded picture")
        best = max(imgs, key=lambda i: i.get("width", 0))
        return best["source"], photo_id, token

    def target(self, key):
        spec = PLATFORMS[key]
        token = self.tokens.get(spec["token_var"])
        if not token:
            raise GraphError("no %s in tokens file" % spec["token_var"])
        obj_id = self.tokens.get(spec["id_var"]) or spec["id_default"]
        if not obj_id:
            raise GraphError("no %s in tokens file" % spec["id_var"])
        return spec["kind"], obj_id, token

    # --- Facebook
    def fb_post(self, page_id, token, text, image_url, published=True):
        flag = "true" if published else "false"
        if image_url and not is_url(image_url):
            r = self.upload("%s/photos" % page_id, token, local_path(image_url),
                            {"caption": text, "published": flag})
            return r.get("post_id") or r.get("id")
        if image_url:
            r = self.call("POST", "%s/photos" % page_id, token,
                          {"url": image_url, "caption": text, "published": flag})
            return r.get("post_id") or r.get("id")
        r = self.call("POST", "%s/feed" % page_id, token, {"message": text, "published": flag})
        return r.get("id")

    def delete(self, obj_id, token):
        return self.call("DELETE", obj_id, token)

    # --- Instagram
    def ig_container(self, ig_id, token, text, image_url, host_key=None):
        temp = None
        if not is_url(image_url):
            image_url, temp_id, temp_token = self.host_local_image(host_key, local_path(image_url))
            temp = (temp_id, temp_token)
        try:
            return self._ig_container(ig_id, token, text, image_url)
        finally:
            if temp:  # Instagram has its own copy once FINISHED
                try:
                    self.delete(temp[0], temp[1])
                except GraphError:
                    pass

    def _ig_container(self, ig_id, token, text, image_url):
        r = self.call("POST", "%s/media" % ig_id, token, {"image_url": image_url, "caption": text})
        cid = r.get("id")
        for _ in range(30):
            st = self.call("GET", cid, token, {"fields": "status_code"}).get("status_code")
            if st == "FINISHED":
                return cid
            if st in ("ERROR", "EXPIRED"):
                raise GraphError("IG container status %s" % st)
            time.sleep(2)
        raise GraphError("IG container not ready after 60 s")

    def ig_publish(self, ig_id, token, container_id):
        r = self.call("POST", "%s/media_publish" % ig_id, token, {"creation_id": container_id})
        return r.get("id")


def load_tokens(cfg):
    path = cfg["TOKENS_FILE"]
    if not os.path.exists(path):
        raise SystemExit("Tokens file not found: %s" % path)
    return load_env_file(path)


# ---------------------------------------------------------------- commands

def lock_or_exit():
    os.makedirs(os.path.join(HERE, "logs"), exist_ok=True)
    fh = open(os.path.join(HERE, "logs", ".lock"), "w")
    try:
        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print("Another run is in progress, exiting.")
        sys.exit(0)
    return fh


def cmd_run(cfg, dry, now):
    tz = ZoneInfo(cfg["TIMEZONE"])
    now = now or datetime.now(tz)
    max_late = timedelta(minutes=int(cfg["MAX_LATE_MINUTES"]))
    rows = read_calendar(cfg["CALENDAR"])
    rules = load_rules()
    graph = None if dry else Graph(cfg, load_tokens(cfg))
    changed = False
    due_count = 0

    for row in rows:
        if row["status"] not in (APPROVED, PARTIAL):
            continue
        problems = validate_row(row, tz)
        if problems:
            if not dry:
                row["status"], row["note"] = ERROR, "; ".join(problems)
                changed = True
            log("row %s: invalid: %s" % (row["id"], "; ".join(problems)))
            continue
        when = parse_time(row["publish_at"], tz)
        if when > now:
            continue
        if now - when > max_late and row["status"] == APPROVED:
            log("row %s: missed (planned %s, more than %s min ago), not publishing"
                % (row["id"], row["publish_at"], cfg["MAX_LATE_MINUTES"]))
            if not dry:
                row["status"] = MISSED
                row["note"] = "missed: computer was off/asleep; change publish_at and set approved again"
                changed = True
                notify(cfg, "Autopost", "Пропущено пост %s, потрібне нове погодження" % row["id"])
            continue

        due_count += 1
        for title, _why in review_row(row, rules, rows):
            log("row %s: recommendation: %s" % (row["id"], title))
        done = done_map(row)
        todo = [p for p in row_platforms(row) if p not in done]
        if dry:
            log("[dry-run] row %s due (%s): would publish to %s; text: %r; image: %s"
                % (row["id"], row["publish_at"], ", ".join(todo) or "nothing left",
                   row["text"][:80], row["image_url"] or "-"))
            if row.get("image_ig"):
                log("[dry-run]   instagram picture: %s" % row["image_ig"])
            continue

        errors = []
        for p in todo:
            try:
                kind, obj_id, token = graph.target(p)
                if kind == "fb":
                    pid = graph.fb_post(obj_id, token, row["text"], image_for(row, "fb"), published=True)
                else:
                    cid = graph.ig_container(obj_id, token, row["text"], image_for(row, "ig"),
                                             PLATFORMS[p].get("host"))
                    pid = graph.ig_publish(obj_id, token, cid)
                set_done(row, p, pid)
                log("row %s: published to %s -> %s" % (row["id"], p, pid))
            except GraphError as e:
                errors.append("%s: %s" % (p, e))
                log("row %s: ERROR on %s: %s" % (row["id"], p, e))
            # save after every platform so a crash never causes a double post
            row["status"] = PARTIAL
            write_calendar(cfg["CALENDAR"], rows)

        if errors:
            # stop retrying; already published platforms stay in "result" and
            # are skipped when the row is set to approved again
            row["status"] = ERROR
            row["note"] = " | ".join(errors)
            notify(cfg, "Autopost: помилка", "Пост %s: %s" % (row["id"], errors[0]))
        else:
            row["status"] = PUBLISHED
            row["published_at"] = datetime.now(tz).strftime("%Y-%m-%d %H:%M")
            row["note"] = ""
            notify(cfg, "Autopost", "Опубліковано пост %s" % row["id"])
        changed = True

    if changed:
        write_calendar(cfg["CALENDAR"], rows)
    if due_count:
        log("%srun finished: %d due row(s)" % ("[dry-run] " if dry else "", due_count))


def cmd_check(cfg):
    tz = ZoneInfo(cfg["TIMEZONE"])
    rows = read_calendar(cfg["CALENDAR"])
    print("Mode: %s | calendar: %s | %d rows" % (cfg["MODE"], cfg["CALENDAR"], len(rows)))
    bad = 0
    for r in rows:
        p = validate_row(r, tz)
        if p:
            bad += 1
            print("  row %s: %s" % (r["id"], "; ".join(p)))
    print("Calendar: %s" % ("OK" if not bad else "%d row(s) with problems" % bad))
    tokens = load_tokens(cfg)
    graph = Graph(cfg, tokens)
    for key in PLATFORMS:
        try:
            kind, obj_id, token = graph.target(key)
            fields = "name" if kind == "fb" else "username"
            r = graph.call("GET", obj_id, token, {"fields": fields})
            print("  %-14s OK  %s" % (key, r.get(fields)))
        except GraphError as e:
            print("  %-14s FAIL %s" % (key, e))
    try:
        _, ig_id, token = graph.target("ig_brand")
        lim = graph.call("GET", "%s/content_publishing_limit" % ig_id, token, {"fields": "quota_usage,config"})
        print("  IG publishing limit:", json.dumps(lim.get("data", lim), ensure_ascii=False))
    except GraphError as e:
        print("  IG publishing limit: FAIL %s" % e)


def cmd_test(cfg, row_id):
    tz = ZoneInfo(cfg["TIMEZONE"])
    rows = [r for r in read_calendar(cfg["CALENDAR"]) if r["id"] == row_id]
    if not rows:
        raise SystemExit("row %s not found" % row_id)
    row = rows[0]
    problems = validate_row(row, tz)
    if problems:
        raise SystemExit("row %s invalid: %s" % (row_id, "; ".join(problems)))
    graph = Graph(cfg, load_tokens(cfg))
    print("Safe test of row %s (nothing becomes public, calendar unchanged)" % row_id)
    for p in row_platforms(row):
        try:
            kind, obj_id, token = graph.target(p)
            if kind == "fb":
                pid = graph.fb_post(obj_id, token, row["text"], image_for(row, "fb"), published=False)
                print("  %s: unpublished post created %s" % (p, pid))
                graph.delete(pid, token)
                print("  %s: deleted again" % p)
            else:
                cid = graph.ig_container(obj_id, token, row["text"], image_for(row, "ig"),
                                         PLATFORMS[p].get("host"))
                print("  %s: container %s FINISHED, NOT published (expires in 24 h)" % (p, cid))
        except GraphError as e:
            print("  %s: FAIL %s" % (p, e))


def cmd_review(cfg, row_id=None):
    """Recommendations before approving: Meta monetization / reach rules."""
    tz = ZoneInfo(cfg["TIMEZONE"])
    rules = load_rules()
    if not rules:
        raise SystemExit("rules/content-rules.json not found or invalid")
    rows = read_calendar(cfg["CALENDAR"])
    targets = [r for r in rows if (r["id"] == row_id if row_id else r["status"] in (DRAFT, APPROVED))]
    if row_id and not targets:
        raise SystemExit("row %s not found" % row_id)
    for r in targets:
        problems = validate_row(r, tz)
        recs = review_row(r, rules, rows)
        print("Row %s (%s, %s): %s" % (r["id"], r["status"], r["publish_at"],
              "OK, no warnings" if not (problems or recs) else "%d warning(s)" % (len(problems) + len(recs))))
        for p in problems:
            print("  [ERROR] %s" % p)
        for title, why in recs:
            print("  [!] %s\n      %s" % (title, why))
    print("\nCheck by eye before approving:")
    for item in rules.get("manual_checklist", []):
        print("  - " + item)


def cmd_list(cfg):
    for r in read_calendar(cfg["CALENDAR"]):
        print("%-4s %-16s %-10s %-35s %s" % (r["id"], r["publish_at"], r["status"],
                                              r["platforms"], r["text"][:40].replace("\n", " ")))


def main(argv):
    cfg = settings()
    args = list(argv)
    now = None
    if "--now" in args:
        i = args.index("--now")
        now = parse_time(args[i + 1], ZoneInfo(cfg["TIMEZONE"]))
        del args[i:i + 2]
    dry = "--dry-run" in args
    args = [a for a in args if a != "--dry-run"]
    cmd = args[0] if args else "run"

    if cmd == "run":
        _lock = lock_or_exit()
        if cfg["MODE"] != "live":
            dry = True
        if now and not dry:
            raise SystemExit("--now is only allowed with dry-run")
        cmd_run(cfg, dry, now)
    elif cmd == "check":
        cmd_check(cfg)
    elif cmd == "test" and len(args) > 1:
        cmd_test(cfg, args[1])
    elif cmd == "review":
        cmd_review(cfg, args[1] if len(args) > 1 else None)
    elif cmd == "list":
        cmd_list(cfg)
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
