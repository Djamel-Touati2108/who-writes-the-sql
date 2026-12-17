import json, sys, time, urllib.parse, urllib.request
BASE = "http://localhost:4001/cubejs-api/v1/load?query="
def load(q, timeout=600):
    url = BASE + urllib.parse.quote(json.dumps(q))
    t = time.time()
    while True:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            d = json.load(r)
        if d.get("error") == "Continue wait":
            time.sleep(1); continue
        d["_secs"] = round(time.time() - t, 1)
        return d
if __name__ == "__main__":
    print(json.dumps(load(json.loads(sys.argv[1])), indent=1)[:4000])
