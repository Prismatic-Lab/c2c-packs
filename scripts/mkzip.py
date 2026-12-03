import json, os, sys, zipfile, hashlib
pid, kind = sys.argv[1], sys.argv[2]; d = os.path.join(os.path.dirname(__file__), "build", pid)
files = sorted(f for f in os.listdir(d) if f != "pack.json")
json.dump({"id": pid, "version": 1, "kind": kind, "files": files}, open(os.path.join(d, "pack.json"), "w"), indent=1)
out = os.path.join(os.path.dirname(__file__), "dist", pid + ".zip"); os.makedirs(os.path.dirname(out), exist_ok=True)
with zipfile.ZipFile(out, "w") as z:
    for f in ["pack.json"] + files:
        st = zipfile.ZIP_STORED if f.endswith(".gz") else zipfile.ZIP_DEFLATED
        z.write(os.path.join(d, f), f, compress_type=st, compresslevel=9 if st == zipfile.ZIP_DEFLATED else None)
h = hashlib.sha256(open(out, "rb").read()).hexdigest()
print(pid, os.path.getsize(out), h)
