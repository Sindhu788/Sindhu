"""CI helper: log the fake guest in and print a Lighthouse --extra-headers JSON with the session cookie (local CI only)."""
import json
import sys
import urllib.request

base = sys.argv[1]
r = urllib.request.urlopen(base + "/api/auth/csrf")
csrf_cookie = [h for h in r.headers.get_all("Set-Cookie") if h.startswith("csrf=")][0].split(";")[0]
tok = json.loads(r.read())["csrf"]
req = urllib.request.Request(base + "/api/auth/login", method="POST", data=json.dumps({"username": "guest-river07", "password": "oak-river-moon-123"}).encode(),
                             headers={"Content-Type": "application/json", "X-Login-CSRF": tok, "Cookie": csrf_cookie})
resp = urllib.request.urlopen(req)
sid = [h for h in resp.headers.get_all("Set-Cookie") if h.startswith("sid=")][0].split(";")[0]
print(json.dumps({"Cookie": sid}))
