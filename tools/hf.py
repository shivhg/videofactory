#!/usr/bin/env python3
"""Small Higgsfield API helper.

  hf.py upload <file>                      -> prints a public URL for the file
  hf.py run <model> <params.json> <out>    -> submits, waits, downloads result to <out>

The key is read from the file named in HF_KEY_FILE. Every paid request is
appended to requests.jsonl next to this script.
"""
import json, mimetypes, os, ssl, sys, time, urllib.request, urllib.error, uuid

try:  # the project environment has no system certificates; use the certifi bundle when present
    import certifi
    urllib.request.install_opener(urllib.request.build_opener(
        urllib.request.HTTPSHandler(context=ssl.create_default_context(cafile=certifi.where()))))
except ImportError:
    pass

API = "https://api.higgsfield.ai"
HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "requests.jsonl")


def key():
    with open(os.environ["HF_KEY_FILE"]) as f:
        return "".join(f.read().split())


def call(method, url, body=None, headers=None, auth=True, raw=None, timeout=120):
    h = {"User-Agent": "hf-helper/1.0"}
    if auth:
        h["Authorization"] = "Key " + key()
    data = raw
    if body is not None:
        data = json.dumps(body).encode()
        h["Content-Type"] = "application/json"
    h.update(headers or {})
    req = urllib.request.Request(url, data=data, method=method, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def upload(path):
    ctype = mimetypes.guess_type(path)[0] or "application/octet-stream"
    st, b = call("POST", API + "/files/generate-upload-url", {"content_type": ctype})
    if st != 200:
        sys.exit(f"upload-url failed {st}: {b[:300]!r}")
    u = json.loads(b)
    with open(path, "rb") as f:
        st, b = call("PUT", u["upload_url"], raw=f.read(), headers=u["upload_headers"], auth=False, timeout=600)
    if st not in (200, 201, 204):
        sys.exit(f"upload failed {st}: {b[:300]!r}")
    return u["public_url"]


def run(model, params_file, out, max_minutes=45):
    with open(params_file) as f:
        params = json.load(f)
    st, b = call("POST", f"{API}/{model}", params, headers={"Idempotency-Key": str(uuid.uuid4())})
    if st not in (200, 201, 202):
        sys.exit(f"submit failed {st}: {b[:600].decode(errors='replace')}")
    r = json.loads(b)
    rid, status_url = r["request_id"], r["status_url"]
    with open(LOG, "a") as f:
        f.write(json.dumps({"t": time.strftime("%H:%M:%S"), "model": model, "request_id": rid,
                            "out": out, "duration": params.get("duration"),
                            "resolution": params.get("resolution")}) + "\n")
    print(f"submitted {rid}", flush=True)
    t0, last = time.time(), None
    while time.time() - t0 < max_minutes * 60:
        time.sleep(6)
        st, b = call("GET", status_url)
        if st != 200:
            continue
        s = json.loads(b)
        if s["status"] != last:
            last = s["status"]
            print(f"  {last} at {int(time.time() - t0)}s", flush=True)
        if s["status"] in ("completed", "failed", "nsfw", "canceled"):
            break
    else:
        sys.exit(f"timed out waiting for {rid}")
    if s["status"] != "completed":
        sys.exit(f"{rid} ended as {s['status']}: {s.get('error')}")
    url = (s.get("video") or {}).get("url") or (s.get("images") or [{}])[0].get("url")
    if not url:
        sys.exit(f"no output url in {json.dumps(s)[:500]}")
    req = urllib.request.Request(url, headers={"User-Agent": "hf-helper/1.0"})
    with urllib.request.urlopen(req, timeout=600) as resp, open(out, "wb") as f:
        f.write(resp.read())
    print(f"saved {out} ({os.path.getsize(out)} bytes) in {int(time.time() - t0)}s", flush=True)
    print(url)


if __name__ == "__main__":
    if sys.argv[1] == "upload":
        print(upload(sys.argv[2]))
    elif sys.argv[1] == "run":
        run(sys.argv[2], sys.argv[3], sys.argv[4])
