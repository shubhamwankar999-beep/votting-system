import urllib.request, urllib.error, json, http.cookiejar

opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))

def api(path, payload=None):
    req = urllib.request.Request('http://localhost:5000' + path, data=json.dumps(payload).encode() if payload else None, headers={'Content-Type': 'application/json'})
    try:
        with opener.open(req) as resp:
            return resp.status, json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode())

print("Login Admin:", api('/login', {'voter_id': 'ADMIN123', 'password': 'adminpass'}))
print("Add Party:", api('/admin/add_party', {'code': 'MNS', 'name': 'Maharashtra Navnirman Sena', 'icon': '\U0001f682'}))
