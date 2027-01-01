# -*- coding: utf-8 -*-
"""색을 적는 다섯 가지 방법의 비교: 100장면 x 5조건 x 두 모델 = 1,000장.
  python run.py
빠른 FLUX.2 모델 파일이 없으면 받고, ComfyUI(포트 8189)가 켜지면 FLUX.2 500장, Qwen 500장을 차례로 그린다.
언제 멈춰도 같은 명령으로 이어진다. 처음 네 장면이 끝나면 preview.jpg를 만든다. 다 끝나면 color_result.zip으로 묶는다."""
import csv, hashlib, io, json, os, shutil, struct, sys, time, urllib.error, urllib.parse, urllib.request, uuid, zipfile
try: from PIL import Image, ImageDraw
except ImportError: sys.exit("Pillow가 없습니다. conda activate D:\\users\\mrobo\\comfyui21 을 먼저 실행해 주세요.")
HERE = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(HERE, *a)
BASE = os.environ.get("COMFY_URL", "http://127.0.0.1:8189"); COMFY = os.environ.get("COMFY21", r"I:\AI\ComfyUI_21")
CONDS = ("none", "name_list", "code_list", "name_target", "code_target"); MODELS = ("flux2", "qwen21")
HF = "https://huggingface.co/Comfy-Org/"
FILES = [("diffusion_models", "flux-2-klein-4b.safetensors", HF + "flux2-klein-4B/resolve/main/split_files/diffusion_models/flux-2-klein-4b.safetensors"),
         ("text_encoders", "qwen_3_4b.safetensors", HF + "flux2-klein-4B/resolve/main/split_files/text_encoders/qwen_3_4b.safetensors"),
         ("vae", "flux2-vae.safetensors", HF + "flux2-dev/resolve/main/split_files/vae/flux2-vae.safetensors")]
UNET, CLIP, VAE = (f[1] for f in FILES)
Q = ("qwen_image_2.1_int8_convrot.safetensors", "qwen3vl_8b_int8_convrot.safetensors", "qwen_image_2.1_vae_bf16.safetensors")
class Stop(Exception): pass
class Down(Exception): pass
LOCAL = urllib.request.build_opener(urllib.request.ProxyHandler({}))
def req(path, data=None, head=None, timeout=60):
    try:
        with LOCAL.open(urllib.request.Request(BASE + path, data, head or {}), timeout=timeout) as r: return r.read()
    except urllib.error.HTTPError as e: raise Stop(f"ComfyUI가 요청을 받지 않았습니다(HTTP {e.code}).\n" + e.read().decode("utf-8", "replace")[:1500])
    except (urllib.error.URLError, OSError) as e: raise Down(str(e))
def js(path, obj=None, timeout=60): return json.loads(req(path, None if obj is None else json.dumps(obj).encode(), {"Content-Type": "application/json"}, timeout))
def whole(path):
    """safetensors 머리말에 적힌 길이와 실제 파일 길이가 같은지 본다(받다가 끊긴 파일을 가려냄)."""
    try:
        n = os.path.getsize(path)
        with open(path, "rb") as f:
            h = struct.unpack("<Q", f.read(8))[0]
            if h > 100_000_000 or h + 8 > n: return False
            d = json.loads(f.read(h))
        return 8 + h + max(v["data_offsets"][1] for k, v in d.items() if k != "__metadata__") == n
    except (OSError, ValueError, KeyError, struct.error): return False
def download():
    if not os.path.isdir(os.path.join(COMFY, "models")): raise Stop(f"{COMFY}\\models 폴더가 없습니다. ComfyUI 2.1의 위치를 알려 주세요.")
    todo = []
    for d, n, u in FILES:
        p = os.path.join(COMFY, "models", d, n)
        if not os.path.exists(p): todo.append((p, n, u))
        elif not whole(p): raise Stop(f"이미 있는 파일이 온전하지 않습니다. 이 파일을 지우고 다시 실행해 주세요.\n  {p}")
        else: print(f"[모델] {n} 있음")
    if todo and shutil.disk_usage(COMFY).free < 12 * 2 ** 30: raise Stop("ComfyUI가 있는 드라이브에 빈 자리가 12GB보다 적습니다.")
    for p, n, u in todo:
        os.makedirs(os.path.dirname(p), exist_ok=True); t = p + ".part"
        for k in range(3):
            try:
                with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "flux-test"}), timeout=120) as r, open(t, "wb") as f:
                    size = int(r.headers.get("Content-Length") or 0); got = 0; last = 0
                    while True:
                        b = r.read(1 << 22)
                        if not b: break
                        f.write(b); got += len(b)
                        if time.time() - last > 5: last = time.time(); print(f"\r[받기] {n}  {got / 1e9:.2f} / {size / 1e9:.2f} GB   ", end="", flush=True)
                print()
                if whole(t): os.replace(t, p); break
                print("  파일이 끝까지 오지 않아 다시 받습니다.")
            except (urllib.error.URLError, OSError) as e: print(f"\n  받기 실패({k + 1}/3): {e}"); time.sleep(5)
        else: raise Stop(f"{n}을(를) 받지 못했습니다. 인터넷 연결을 확인하고 같은 명령을 다시 실행해 주세요.")
def options(info, node, field):
    s = info[node]["input"]["required"][field]; return s[0] if isinstance(s[0], list) else s[1].get("options", [])
def ready():
    told = False
    while True:
        try: st = js("/system_stats", timeout=8); break
        except Down:
            if not told: told = True; print("\n[대기] ComfyUI를 기다립니다. 다른 Anaconda Prompt 창에서 아래 세 줄을 실행해 주세요.\n  conda activate D:\\users\\mrobo\\comfyui21\n  cd /d I:\\AI\\ComfyUI_21\n  python main.py --listen 127.0.0.1 --port 8189\n이 창은 그대로 두면 이어서 진행합니다.", flush=True)
            time.sleep(5)
    info = js("/object_info"); need = ["EmptyFlux2LatentImage", "Flux2Scheduler", "ReferenceLatent", "ConditioningZeroOut", "ImageScaleToTotalPixels", "TextEncodeQwenImage21"]
    miss = [n for n in need if n not in info]
    if miss: raise Stop("ComfyUI에 필요한 노드가 없습니다: " + ", ".join(miss))
    for names in ((UNET, CLIP, VAE), Q):
        for (node, field), n in zip((("UNETLoader", "unet_name"), ("CLIPLoader", "clip_name"), ("VAELoader", "vae_name")), names):
            if n not in options(info, node, field): raise Stop(f"ComfyUI 목록에 {n}이(가) 없습니다. ComfyUI를 껐다 켠 뒤 같은 명령을 다시 실행해 주세요.")
    return st, "QwenImage21Cache" in info
UP = {}
def upload(rel):
    if rel in UP: return UP[rel]
    with open(P(rel), "rb") as f: data = f.read()
    b = "----b" + uuid.uuid4().hex; name = "colortest_" + hashlib.sha256(data).hexdigest()[:12] + ".png"; body = b""
    for k, v in (("overwrite", "true"), ("type", "input")): body += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    body += f'--{b}\r\nContent-Disposition: form-data; name="image"; filename="{name}"\r\nContent-Type: image/png\r\n\r\n'.encode() + data + f"\r\n--{b}--\r\n".encode()
    r = json.loads(req("/upload/image", body, {"Content-Type": "multipart/form-data; boundary=" + b})); UP[rel] = (r["subfolder"] + "/" if r.get("subfolder") else "") + r["name"]; return UP[rel]
N = lambda t, **i: dict(class_type=t, inputs=i)
def flux2(s, prompt, cache):
    """공식 템플릿(FLUX.2 Klein 4B Distilled 편집)과 같은 연결과 설정: 4단계, cfg 1, euler."""
    w, h = s["size"]
    return {"1": N("UNETLoader", unet_name=UNET, weight_dtype="default"), "3": N("CLIPLoader", clip_name=CLIP, type="flux2", device="default"), "4": N("VAELoader", vae_name=VAE),
            "5": N("CLIPTextEncode", clip=["3", 0], text=prompt), "7": N("ConditioningZeroOut", conditioning=["5", 0]),
            "21": N("LoadImage", image=upload(s["ref"])), "22": N("ImageScaleToTotalPixels", image=["21", 0], upscale_method="lanczos", megapixels=1.0, resolution_steps=16), "23": N("VAEEncode", pixels=["22", 0], vae=["4", 0]),
            "24": N("ReferenceLatent", conditioning=["5", 0], latent=["23", 0]), "25": N("ReferenceLatent", conditioning=["7", 0], latent=["23", 0]),
            "6": N("EmptyFlux2LatentImage", width=w, height=h, batch_size=1), "8": N("Flux2Scheduler", steps=4, width=w, height=h), "12": N("KSamplerSelect", sampler_name="euler"), "13": N("RandomNoise", noise_seed=s["seed"]),
            "14": N("CFGGuider", model=["1", 0], positive=["24", 0], negative=["25", 0], cfg=1.0),
            "9": N("SamplerCustomAdvanced", noise=["13", 0], guider=["14", 0], sampler=["12", 0], sigmas=["8", 0], latent_image=["6", 0]),
            "10": N("VAEDecode", samples=["9", 0], vae=["4", 0]), "11": N("PreviewImage", images=["10", 0])}
def qwen21(s, prompt, cache):
    """LoRA 비교 저장소(lab_02)의 qwen21과 같은 연결과 설정: 25단계, cfg 1, euler/simple."""
    w, h = s["size"]
    g = {"1": N("UNETLoader", unet_name=Q[0], weight_dtype="default"), "3": N("CLIPLoader", clip_name=Q[1], type="qwen_image", device="default"), "4": N("VAELoader", vae_name=Q[2]), "21": N("LoadImage", image=upload(s["ref"])),
         "5": N("TextEncodeQwenImage21", clip=["3", 0], prompt=prompt, negative_prompt="", resolution=1024, vae=["4", 0]), "6": N("EmptyLatentImage", width=w, height=h, batch_size=1),
         "9": N("KSampler", model=["1", 0], positive=["5", 0], negative=["5", 1], latent_image=["6", 0], seed=s["seed"], steps=25, cfg=1.0, sampler_name="euler", scheduler="simple", denoise=1.0),
         "10": N("VAEDecode", samples=["9", 0], vae=["4", 0]), "11": N("PreviewImage", images=["10", 0])}
    g["5"]["inputs"]["images.image_1"] = ["21", 0]
    if cache: g["2"] = N("QwenImage21Cache", model=["1", 0], device="auto", dtype="default"); g["9"]["inputs"]["model"] = ["2", 0]
    return g
GRAPH = dict(flux2=flux2, qwen21=qwen21)
def draw(g):
    t0 = time.time(); pid = js("/prompt", dict(prompt=g, client_id="colortest"))["prompt_id"]
    while True:
        time.sleep(.5); h = js("/history/" + pid).get(pid)
        if h:
            s = h.get("status", {})
            if s.get("status_str") == "error": raise RuntimeError(next((str(m[1].get("exception_message")) for m in s.get("messages", []) if m[0] == "execution_error"), "내용 없음")[:700])
            im = h.get("outputs", {}).get("11", {}).get("images")
            if im: break
            if s.get("completed"): raise RuntimeError("끝났지만 그림이 없음")
        if time.time() - t0 > 1800: raise RuntimeError("30분이 지나도 끝나지 않음")
    ms = {m[0]: m[1].get("timestamp") for m in h["status"].get("messages", [])}; a, b = ms.get("execution_start"), ms.get("execution_success")
    return req("/view?" + urllib.parse.urlencode({k: im[0][k] for k in ("filename", "subfolder", "type")}), timeout=180), (b - a) / 1000 if a and b else time.time() - t0
def out(m, s, c): return P("out", m, f"{s['id']}__{c}.png")
def preview(S):
    W, H = 200, 300; sheet = Image.new("RGB", (W * 5, (H + 20) * 4), "white"); d = ImageDraw.Draw(sheet)
    for y, s in enumerate(S[:4]):
        for x, c in enumerate(CONDS): sheet.paste(Image.open(out("flux2", s, c)).convert("RGB").resize((W, H)), (x * W, y * (H + 20) + 20)); d.text((x * W + 4, y * (H + 20) + 4), f"{s['id']} {c}", fill="black")
    sheet.save(P("preview.jpg"), quality=90); print("  [미리보기] preview.jpg를 만들었습니다. 올려 주시면 먼저 확인하겠습니다. 그리기는 계속됩니다.", flush=True)
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""): h.update(b)
    return h.hexdigest()
def main():
    with open(P("scenes.jsonl"), encoding="utf-8") as f: S = [json.loads(l) for l in f]
    download(); st, cache = ready()
    try:
        import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    except AttributeError: pass
    for m in MODELS: os.makedirs(P("out", m), exist_ok=True)
    with open(P("out", "system.json"), "w", encoding="utf-8") as f: json.dump(st, f, ensure_ascii=False, indent=1)
    lp = P("out", "log.csv"); new = not os.path.exists(lp); lost = 0; failed = []
    with open(lp, "a", newline="", encoding="utf-8-sig") as f:
        log = csv.writer(f)
        if new: log.writerow("time model scene cond seed seconds sha256".split())
        for m in MODELS:
            todo = [(s, c) for s in S for c in CONDS if not os.path.exists(out(m, s, c))]; pace = []; bad = 0
            print(f"[{m}] {len(S) * 5}장 가운데 남은 것 {len(todo)}장", flush=True)
            for i, (s, c) in enumerate(todo, 1):
                for k in range(3):
                    try: b, sec = draw(GRAPH[m](s, s["prompts"][c], cache)); Image.open(io.BytesIO(b)).load(); break
                    except Down: print("  ComfyUI 연결이 끊겨 기다립니다.", flush=True); UP.clear(); ready()
                    except RuntimeError as e: print(f"  실패({k + 1}/3) {s['id']} {c}: {e}", flush=True); time.sleep(3)
                else:
                    failed.append((m, s["id"], c)); bad += 1
                    if bad >= 3: raise Stop("세 장이 이어서 실패했습니다. 위 글을 그대로 보내 주세요. 만든 그림은 남아 있습니다.")
                    continue
                bad = 0; p = out(m, s, c)
                with open(p + ".part", "wb") as g: g.write(b)
                os.replace(p + ".part", p); log.writerow([time.strftime("%Y-%m-%d %H:%M:%S"), m, s["id"], c, s["seed"], round(sec, 1), hashlib.sha256(b).hexdigest()]); f.flush(); pace = (pace + [sec])[-20:]
                if i % 5 == 0 or i == len(todo): r = sorted(pace)[len(pace) // 2]; print(f"  {time.strftime('%H:%M')}  {m} {i}/{len(todo)}  한 장 {r:.0f}초  이 모델 남은 시간 약 {r * (len(todo) - i) / 3600:.1f}시간", flush=True)
                if m == "flux2" and not os.path.exists(P("preview.jpg")) and all(os.path.exists(out(m, x, y)) for x in S[:4] for y in CONDS): preview(S)
    if failed: raise Stop(f"빠진 그림이 {len(failed)}장 있습니다. 같은 명령을 다시 실행하면 빠진 것만 그립니다. {failed[:5]}")
    print("[묶기] 그림을 줄여 묶습니다(몇 분 걸림).", flush=True)
    with open(P("out", "models.json"), "w", encoding="utf-8") as f: json.dump({n: sha(os.path.join(COMFY, "models", d, n)) for d, n in [x[:2] for x in FILES] + list(zip(("diffusion_models", "text_encoders", "vae"), Q)) if os.path.exists(os.path.join(COMFY, "models", d, n))}, f, indent=1)
    with zipfile.ZipFile(P("color_result.zip"), "w", zipfile.ZIP_STORED) as z:
        for n in ("log.csv", "system.json", "models.json"): z.write(P("out", n), n)
        for m in MODELS:
            for s in S:
                for c in CONDS:
                    b = io.BytesIO(); im = Image.open(out(m, s, c)).convert("RGB"); im.thumbnail((768, 768), Image.LANCZOS); im.save(b, "WEBP", quality=90); z.writestr(f"{m}/{s['id']}__{c}.webp", b.getvalue())
    print(f"\n끝났습니다. 이 파일을 올려 주세요: {P('color_result.zip')}")
if __name__ == "__main__":
    try: main()
    except Stop as e: print("\n멈춤: " + str(e)); sys.exit(1)
    except Down as e: print("\n멈춤: ComfyUI와 연결이 끊겼습니다. ComfyUI 창을 확인하고 같은 명령을 다시 실행해 주세요. " + str(e)[:200]); sys.exit(1)
    except KeyboardInterrupt: print("\n멈췄습니다. 같은 명령을 다시 실행하면 이어집니다."); sys.exit(130)
