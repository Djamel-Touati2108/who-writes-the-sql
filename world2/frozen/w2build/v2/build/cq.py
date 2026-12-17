"""Small helpers: query a Cube server over REST and Postgres directly (read-only)."""
import json, time, base64, hmac, hashlib, urllib.request, urllib.parse, urllib.error
import psycopg2


def token():
    h = base64.urlsafe_b64encode(json.dumps({"alg": "HS256", "typ": "JWT"}).encode()).rstrip(b"=")
    p = base64.urlsafe_b64encode(json.dumps({"iat": int(time.time()), "exp": int(time.time()) + 86400}).encode()).rstrip(b"=")
    s = base64.urlsafe_b64encode(hmac.new(b"world2-local-secret", h + b"." + p, hashlib.sha256).digest()).rstrip(b"=")
    return (h + b"." + p + b"." + s).decode()


def cube(query, port=4002, timeout=600):
    url = f"http://localhost:{port}/cubejs-api/v1/load?query=" + urllib.parse.quote(json.dumps(query))
    t0 = time.time()
    while True:
        req = urllib.request.Request(url, headers={"Authorization": token()})
        try:
            r = json.load(urllib.request.urlopen(req, timeout=timeout))
        except urllib.error.HTTPError as e:
            body = e.read().decode()
            raise RuntimeError(f"{e.code}: {body[:500]}")
        if r.get("error") == "Continue wait":
            if time.time() - t0 > timeout:
                raise TimeoutError(str(query))
            time.sleep(1)
            continue
        if "error" in r:
            raise RuntimeError(r["error"])
        return r["data"]


def meta(port=4002):
    req = urllib.request.Request(f"http://localhost:{port}/cubejs-api/v1/meta", headers={"Authorization": token()})
    return json.load(urllib.request.urlopen(req))


_conn = None


def sql(q, args=None):
    global _conn
    if _conn is None:
        _conn = psycopg2.connect(host="127.0.0.1", port=5433, user="w2_reader", dbname="world2")
        _conn.set_session(readonly=True, autocommit=True)
    with _conn.cursor() as c:
        c.execute(q, args)
        return c.fetchall()


def num(x):
    return None if x is None else float(x)


def close(a, b, tol=1e-6):
    if a is None or b is None:
        return a is None and b is None
    a, b = float(a), float(b)
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))
