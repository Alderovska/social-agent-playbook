#!/usr/bin/env python3
"""
get_token: one-time helper that runs LinkedIn's 3-legged OAuth 2.0 flow for the
"Share on LinkedIn" + "Sign In with LinkedIn using OpenID Connect" products and
writes the resulting access token straight into a tokens file. The token is
never printed to the terminal or put in any URL you can see in your history.

Why this script exists: unlike Facebook's Graph API Explorer, LinkedIn has no
web UI that generates a member access token for you. The only way to get one
is to run this authorization-code flow once per person, per ~60 days (LinkedIn
does not silently refresh self-serve tokens).

Before running this, in your LinkedIn Developer app (module 10):
  - Products: "Share on LinkedIn" and "Sign In with LinkedIn using OpenID Connect" added.
  - Auth tab -> Authorized redirect URLs for your app: add the exact value you
    pass as --redirect-uri (default http://localhost:8765/callback).

Usage:
  python3 get_token.py \\
    --client-id <App ID from the Auth tab> \\
    --tokens-file ~/.config/<you>/linkedin-tokens.env \\
    --key main

The script asks for the Client Secret with hidden input, so it does not end up in
shell history or in the process list.

This opens your browser to LinkedIn, you log in and approve, LinkedIn redirects
back to a tiny local web server this script starts, which exchanges the code
for a token and saves it. Nothing but the code briefly passes through your
browser's address bar; the token itself does not.

STATUS: the OAuth flow was completed on one real app (12.2026). If a step on screen
does not match what LinkedIn shows you, trust what you see and tell the human;
do not guess button names (see instructions-library/linkedin/03-claude-rules.md).
"""
import argparse
import getpass
import http.server
import json
import os
import secrets
import sys
import threading
import urllib.error
import urllib.parse
import urllib.request
import webbrowser

AUTH_URL = "https://www.linkedin.com/oauth/v2/authorization"
TOKEN_URL = "https://www.linkedin.com/oauth/v2/accessToken"
DEFAULT_SCOPE = "openid profile w_member_social"


def parse_args():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--client-id", required=True)
    p.add_argument("--client-secret", help="Avoid: stays in shell history. Omit to be asked safely")
    p.add_argument("--tokens-file", required=True, help="Path to the tokens env file (created if missing)")
    p.add_argument("--key", default="main", help="Short name for this identity, e.g. 'main'")
    p.add_argument("--redirect-uri", default="http://localhost:8765/callback")
    p.add_argument("--scope", default=DEFAULT_SCOPE)
    return p.parse_args()


def set_env_var(path, name, value):
    """Rewrite one KEY=value line in a tokens file without touching the rest.
    Creates the file (mode 600) if it does not exist yet."""
    lines = []
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            lines = f.readlines()
    out, replaced = [], False
    for line in lines:
        if line.strip().startswith(name + "="):
            out.append("%s=%s\n" % (name, value))
            replaced = True
        else:
            out.append(line)
    if not replaced:
        out.append("%s=%s\n" % (name, value))
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.writelines(out)
    os.chmod(tmp, 0o600)
    os.replace(tmp, path)


def exchange_code(code, redirect_uri, client_id, client_secret):
    body = urllib.parse.urlencode({
        "grant_type": "authorization_code", "code": code, "redirect_uri": redirect_uri,
        "client_id": client_id, "client_secret": client_secret}).encode()
    req = urllib.request.Request(TOKEN_URL, data=body, method="POST",
                                 headers={"Content-Type": "application/x-www-form-urlencoded"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        raise SystemExit("Token exchange failed: HTTP %s %s"
                         % (e.code, e.read().decode(errors="replace")[:500]))


def main():
    args = parse_args()
    if not args.client_secret:
        args.client_secret = getpass.getpass("Client Secret (hidden while you type): ").strip()
    if not args.client_secret:
        sys.exit("Client Secret is empty.")
    state = secrets.token_urlsafe(16)
    parsed = urllib.parse.urlparse(args.redirect_uri)
    port = parsed.port or 8765
    path = parsed.path or "/callback"

    result = {}

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            qs = urllib.parse.urlparse(self.path)
            if qs.path != path:
                self.send_response(404)
                self.end_headers()
                return
            params = urllib.parse.parse_qs(qs.query)
            result["code"] = (params.get("code") or [None])[0]
            result["state"] = (params.get("state") or [None])[0]
            result["error"] = (params.get("error_description") or params.get("error") or [None])[0]
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            msg = "Done, you can close this tab." if result.get("code") else \
                  "Error: %s. Go back to the terminal." % result.get("error")
            self.wfile.write(("<html><body><p>%s</p></body></html>" % msg).encode())

        def log_message(self, fmt, *a):  # silence default stderr logging
            pass

    httpd = http.server.HTTPServer(("localhost", port), Handler)
    t = threading.Thread(target=httpd.handle_request, daemon=True)
    t.start()

    auth_url = AUTH_URL + "?" + urllib.parse.urlencode({
        "response_type": "code", "client_id": args.client_id, "redirect_uri": args.redirect_uri,
        "scope": args.scope, "state": state})
    print("Opening your browser to log in to LinkedIn. If it doesn't open, go to:")
    print(auth_url)
    webbrowser.open(auth_url)

    t.join(timeout=300)
    if not result:
        sys.exit("No response from LinkedIn (5 min). Run the script again.")
    if result.get("error"):
        sys.exit("LinkedIn returned an error: %s" % result["error"])
    if result.get("state") != state:
        sys.exit("The state value doesn't match, the response may have been tampered with. Run the script again.")
    if not result.get("code"):
        sys.exit("LinkedIn didn't return a code.")

    tok = exchange_code(result["code"], args.redirect_uri, args.client_id, args.client_secret)
    access_token = tok.get("access_token")
    if not access_token:
        sys.exit("No access_token in the response: %s" % json.dumps(tok)[:300])

    tokens_file = os.path.expanduser(args.tokens_file)
    os.makedirs(os.path.dirname(tokens_file) or ".", exist_ok=True)
    key = args.key.upper()
    set_env_var(tokens_file, "LINKEDIN_ACCESS_TOKEN_%s" % key, access_token)
    set_env_var(tokens_file, "LINKEDIN_CLIENT_ID_%s" % key, args.client_id)
    set_env_var(tokens_file, "LINKEDIN_CLIENT_SECRET_%s" % key, args.client_secret)

    days = int(tok.get("expires_in", 0)) // 86400
    print("Token saved to %s (key %s). Valid for about %d days." % (tokens_file, key, days))
    print("The token was not printed and did not reach the browser.")
    print("Check (after install.sh): "
          "LINKEDIN_TOKENS_FILE=%s python3 selftest.py --account %s --reads-only"
          % (tokens_file, args.key.lower()))


if __name__ == "__main__":
    main()
