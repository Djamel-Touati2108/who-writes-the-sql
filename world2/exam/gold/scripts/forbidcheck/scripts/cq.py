import json, sys, urllib.request, urllib.parse, time
BASE="http://localhost:4001/cubejs-api/v1/load?query="
def run(q, tries=20):
    q=dict(q); q.setdefault("timezone","UTC")
    url=BASE+urllib.parse.quote(json.dumps(q))
    for _ in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                body=json.loads(r.read())
        except urllib.error.HTTPError as e:
            body=json.loads(e.read() or b'{}'); 
            if 'error' in body and body['error']!='Continue wait': return {"ok":False,"error":body['error']}
        if body.get("error")=="Continue wait": time.sleep(1); continue
        if "error" in body: return {"ok":False,"error":body["error"]}
        return {"ok":True,"data":body.get("data",[])}
    return {"ok":False,"error":"timeout (Continue wait)"}
if __name__=="__main__":
    q=json.loads(sys.argv[1]); r=run(q)
    if r["ok"]: print(json.dumps(r["data"][:int(sys.argv[2]) if len(sys.argv)>2 else 15],indent=0))
    else: print("ERROR:",r["error"])
