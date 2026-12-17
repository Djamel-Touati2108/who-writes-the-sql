"""Cube REST client for the extended-metric tests: like cube_query.load, but returns the error body instead of raising."""
import json
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = "http://localhost:4001/cubejs-api/v1/load?query="


def load(q, timeout=900):
    url = BASE + urllib.parse.quote(json.dumps(q))
    t = time.time()
    while True:
        try:
            with urllib.request.urlopen(url, timeout=timeout) as r:
                d = json.load(r)
        except urllib.error.HTTPError as ex:
            body = ex.read().decode()
            try:
                d = json.loads(body)
            except ValueError:
                d = {"error": body}
        if d.get("error") == "Continue wait":
            time.sleep(1)
            continue
        d["_secs"] = round(time.time() - t, 1)
        return d


def psql(sql):
    out = subprocess.run(["psql", "-h", "127.0.0.1", "-p", "5433", "-U", "w2_reader", "-d", "world2", "-X", "-A",
                          "-t", "-F", "|", "-c", sql], capture_output=True, text=True, check=True).stdout
    return [ln.split("|") for ln in out.strip().splitlines() if ln.strip()]


if __name__ == "__main__":
    d = load(json.loads(sys.argv[1]))
    print(json.dumps({k: d.get(k) for k in ("error", "data", "_secs")}, indent=1)[:6000])
