#!/usr/bin/env python3
"""push_in_batches.py — bade repo push ko chhote batches me karo (GitHub 2GiB limit / 502).

    python3 scripts/push_in_batches.py [--repo /path/to/repo] [--batch 15] [--dirs videos,audio,meta]

Kyun: ek saath 360MB push -> "RPC failed; HTTP 502 / unexpected disconnect".
Solution: 15MB ke batches, har batch commit + push, retry 3 (15s gap).
"""

ROOT="/tmp/storege"
def run(cmd, t=240):
    try:
        r=subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=t)
        return r.returncode, (r.stdout+r.stderr)[-200:]
    except subprocess.TimeoutExpired:
        return 124, "timeout"

# jo abhi untracked hain
files=[]
for d in ("audio","meta"):
    p=os.path.join(ROOT,d)
    if not os.path.isdir(p): continue
    for f in sorted(os.listdir(p)):
        files.append((os.path.join(d,f), os.path.getsize(os.path.join(p,f))))
files.append(("README.md", os.path.getsize(os.path.join(ROOT,"README.md"))))
files.sort(key=lambda x:-x[1])
print("remaining files:", len(files), "MB:", round(sum(s for _,s in files)/1e6,1), flush=True)

BATCH=15_000_000
n=0; cur=[]; size=0
def flush(cur):
    global n
    if not cur: return True
    run(["git","add","--"]+cur)
    rc,out=run(["git","commit","-q","-m",f"storage batch {n}: {len(cur)} files"])
    for attempt in range(3):
        rc,out=run(["git","push","-q","origin","main"])
        if rc==0:
            n+=1
            print(f"batch {n}: {len(cur)} files pushed", flush=True)
            return True
        print("push retry", attempt+1, out[:120], flush=True)
        time.sleep(15)
    print("push FAIL after 3 tries", flush=True)
    return False

ok=True
for p,s in files:
    if size+s > BATCH and cur:
        if not flush(cur): ok=False; break
        cur=[]; size=0
    cur.append(p); size+=s
if ok and cur: ok=flush(cur)
print("DONE ok=",ok,"batches=",n, flush=True)
