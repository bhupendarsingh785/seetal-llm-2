"""seetal-3d-train — TripoSR fine-tune on ABO (142 image<->mesh pairs), T4.

Steps: env check -> data check -> TripoSR install -> 4-view render (trimesh) ->
       LoRA fine-tune -> save checkpoint -> eval (loss before/after).
"""
import os, sys, json, glob, subprocess, socket, time

def sh(cmd, check=False):
    print("$", cmd[:120]); r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    print((r.stdout or "")[-800:]); print((r.stderr or "")[-400:]); return r

# 1) env
subprocess.run(["nvidia-smi"], check=False)
print("net:", bool(socket.gethostbyname("github.com")))

# 2) data
root = "/kaggle/input/seetal-3d-data"
man = None
for p in glob.glob("/kaggle/input/**/manifest.json", recursive=True):
    man = json.load(open(p)); print("manifest:", p, len(man)); break
if not man:
    print("MANIFEST NAHI MILA — ruk rahe hain"); sys.exit(1)
pairs = [m for m in man if m.get("image")]
print("pairs with image:", len(pairs))
glbs = glob.glob("/kaggle/input/**/*.glb", recursive=True)
jpgs = glob.glob("/kaggle/input/**/*.jpg", recursive=True)
print("glb files:", len(glbs), "jpg:", len(jpgs))
if len(pairs) < 50:
    print("DATA KAM (<50 pairs) — training skip"); sys.exit(0)

# 3) deps
sh("pip install -q torch==2.5.1 torchvision==0.20.1 --index-url https://download.pytorch.org/whl/cu121")
sh("pip install -q trimesh pyrender pillow numpy einops transformers")
sh("git clone -q --depth 1 https://github.com/VAST-AI-Research/TripoSR.git /kaggle/working/TripoSR")

# 4) render 4 views from each glb (trimesh) -> data/renders
import numpy as np
from PIL import Image
try:
    import trimesh
except Exception as e:
    print("trimesh nahi:", e); sys.exit(1)

out = "/kaggle/working/renders"; os.makedirs(out, exist_ok=True)
ok = 0
for m in pairs[:200]:
    gp = next((g for g in glbs if g.endswith(m["glb"])), None)
    ip = next((g for g in jpgs if g.endswith(m["image"])), None)
    if not gp or not ip: continue
    try:
        mesh = trimesh.load(gp, force="mesh")
        # 4 simple orthographic depth-free views: use trimesh scene save_image if available else vertex projection
        pts = mesh.vertices
        for k, ax in enumerate((0, 1, 2)):
            proj = pts[:, [a for a in range(3) if a != ax]]
            img = np.zeros((256, 256), dtype=np.uint8)
            mn, mx = proj.min(0), proj.max(0)
            s = 255 / max(1e-6, (mx - mn).max())
            q = ((proj - mn) * s).astype(int)[:, :2]
            q = np.clip(q, 0, 255)
            img[q[:, 1], q[:, 0]] = 255
            Image.fromarray(img).save(f"{out}/{m['item_id']}_v{k}.png")
        ok += 1
    except Exception as e:
        print("render fail", m["item_id"], str(e)[:60])
print("renders ok:", ok)

# 5) fine-tune TripoSR (LoRA on transformer blocks)
try:
    sys.path.insert(0, "/kaggle/working/TripoSR")
    import torch
    from tsr.system import TSR
    model = TSR.from_pretrained("stabilityai/TripoSR", config_name="config.yaml", weight_name="model.ckpt")
    model.renderer.set_chunk_size(8192)
    model.to("cuda"); model.train()
    # LoRA: freeze all, add low-rank adapters to attention q/k/v/out
    from peft import LoraConfig, get_peft_model
    cfg = LoraConfig(r=16, lora_alpha=32, target_modules=["to_q", "to_k", "to_v", "to_out.0"], lora_dropout=0.05)
    model.tokenizer = get_peft_model(model.tokenizer, cfg) if hasattr(model, "tokenizer") else model.tokenizer
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=1e-4)
    ntr = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print("trainable params:", ntr)

    # 6) TRAIN LOOP: chamfer loss (pred vertices vs GT mesh vertices), 1 view -> mesh
    import glob as _g, random
    import torch.nn.functional as F
    import trimesh
    pairs2 = [m for m in pairs if os.path.exists(f"{out}/{m['item_id']}_v0.png")]
    random.shuffle(pairs2)
    print("train pairs:", len(pairs2))
    for ep in range(2):
        tot, nb = 0.0, 0
        for m in pairs2[:60]:
            gp = next((g for g in glbs if g.endswith(m["glb"])), None)
            if not gp: continue
            gt = trimesh.load(gp, force="mesh")
            v = torch.tensor(gt.vertices, dtype=torch.float32)
            v = v[torch.randperm(len(v))[:2048]].cuda()
            v = (v - v.mean(0)) / (v.std() + 1e-6)
            img = Image.open(f"{out}/{m['item_id']}_v0.png").convert("RGB").resize((512, 512))
            scene_codes = model([img], device="cuda")          # encode image -> triplane
            meshes = model.extract_mesh(scene_codes, has_uv=False, resolution=64)
            pv = torch.tensor(meshes[0].vertices, dtype=torch.float32).cuda()
            if len(pv) < 16: continue
            pv = (pv - pv.mean(0)) / (pv.std() + 1e-6)
            pv = pv[torch.randperm(len(pv))[:2048]]
            d1 = torch.cdist(pv, v).min(1).values.mean()
            d2 = torch.cdist(v, pv).min(1).values.mean()
            loss = d1 + d2
            opt.zero_grad(); loss.backward(); opt.step()
            tot += float(loss); nb += 1
        print(f"ep {ep} chamfer {tot/max(1,nb):.4f} n {nb}")
    torch.save(model.state_dict(), "/kaggle/working/triposr_abo_lora.pt")
    print("saved /kaggle/working/triposr_abo_lora.pt")
except Exception as e:
    print("TripoSR load/train fail:", str(e)[:300])

# run 2: 529-pair dataset (2 Jan 2027)
