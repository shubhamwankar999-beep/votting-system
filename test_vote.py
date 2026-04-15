"""Quick end-to-end test: register -> login -> vote -> verify"""
import urllib.request, urllib.error, json, http.cookiejar, time

BASE = 'http://localhost:5000'
cj = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))

def api(path, payload=None):
    url = BASE + path
    data = json.dumps(payload).encode() if payload else None
    req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
    try:
        with opener.open(req) as resp:
            body = resp.read().decode()
            return resp.status, json.loads(body) if body.strip().startswith('{') else body
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        try:
            return e.code, json.loads(body)
        except:
            return e.code, body

uid = 'TST' + str(int(time.time()))[-7:]
print(f'=== Using Voter ID: {uid} ===\n')

# 1. Register
code, res = api('/register', {
    'voter_id': uid, 'name': 'Test Voter', 'age': 25,
    'dob': '1999-01-01',
    'aadhaar': str(int(time.time()))[-12:].zfill(12),
    'password': 'testpass', 'fingerprint': 'NONE', 'face_token': 'NONE'
})
print(f'1. Register: {code} -> {res}')
assert code == 200 and res.get('success'), f'Registration failed: {res}'

# 2. Login
code, res = api('/login', {'voter_id': uid, 'password': 'testpass'})
print(f'2. Login:    {code} -> {res}')
assert code == 200 and res.get('success'), f'Login failed: {res}'

# 3. Vote for BJP
code, res = api('/vote', {'party': 'BJP'})
print(f'3. Vote:     {code} -> {res}')
assert code == 200 and res.get('success'), f'Vote failed: {res}'

# 4. Try voting again (should fail with 403)
code, res = api('/vote', {'party': 'INC'})
print(f'4. Re-vote:  {code} -> {res}')
assert code == 403, f'Re-vote should have been blocked: {code} {res}'

# 5. Test vote without session (new opener, no cookies)
opener2 = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
req = urllib.request.Request(BASE + '/vote', data=json.dumps({'party': 'BJP'}).encode(), headers={'Content-Type': 'application/json'})
try:
    with opener2.open(req) as resp:
        code5, body5 = resp.status, json.loads(resp.read().decode())
except urllib.error.HTTPError as e:
    code5, body5 = e.code, json.loads(e.read().decode())
print(f'5. No-session vote: {code5} -> {body5}')
assert code5 == 401, f'Expected 401, got {code5}'

print('\n=== ALL TESTS PASSED ===')
