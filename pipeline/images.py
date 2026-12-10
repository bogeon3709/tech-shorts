"""사진 느낌 그림 (Cloudflare Workers AI, FLUX.1 schnell, 무료 한도 안에서).

실제 제품 사진·로고·사람 얼굴은 쓰지 않고, 일반적인 모양의 제품·부품을 사진처럼 그린다.
실패하면 None (그 장면은 3D 장면으로 바뀜).
"""
import base64
import io
import os

import requests
from PIL import Image

MODEL = "@cf/black-forest-labs/flux-1-schnell"
STYLES = [
    "professional macro product photography, studio lighting, shallow depth of field, dark background, ultra detailed, 8k",
    "cinematic close-up photograph, dramatic rim light, teal and orange lighting, bokeh, high contrast, photorealistic",
    "editorial tech magazine photograph, moody lighting, reflections on glossy black surface, sharp focus",
]
RULES = ("absolutely no text anywhere: no letters, no words, no numbers, no labels, no logos, no brand names, "
         "no human faces, no real people. generic unbranded product")


def has_text(img):
    try:
        import pytesseract
    except Exception:
        return False
    try:
        small = img.convert("L").resize((768, 768))
        d = pytesseract.image_to_data(small, lang="eng", config="--psm 11", output_type=pytesseract.Output.DICT)
        words = [w for w, c in zip(d["text"], d["conf"])
                 if len(w.strip()) >= 3 and float(c) >= 55 and sum(ch.isalnum() for ch in w) >= 3]
        return len(words) > 0
    except Exception:
        return False


def generate(prompt, style_idx=0, tries=3):
    last = None
    for k in range(tries):
        img = _once(prompt, style_idx + k)
        if img is None:
            return last
        if not has_text(img):
            return img
        print("[images] 그림 속 글자 → 다시 그림")
        last = img
    from PIL import ImageFilter
    return last.filter(ImageFilter.GaussianBlur(2)) if last else None


MODELS = [m for m in (os.environ.get("IMAGE_MODELS") or "@cf/black-forest-labs/flux-2-klein-9b,@cf/black-forest-labs/flux-1-schnell").split(",") if m]
_dead = set()  # 이번 실행에서 실패(한도·권한)한 모델은 다시 부르지 않음


def _call(model, full, acc, tok, w=1024, h=1024):
    url = f"https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/{model}"
    hd = {"Authorization": f"Bearer {tok}"}
    if "flux-2" in model:  # FLUX.2 는 multipart 양식으로만 받음
        r = requests.post(url, headers=hd, files={"prompt": (None, full), "width": (None, str(w)), "height": (None, str(h)),
                                                  "steps": (None, "8" if "klein" in model else "20")}, timeout=180)
    else:
        r = requests.post(url, headers=hd, json={"prompt": full, "steps": 8}, timeout=120)
    if not r.ok:
        raise RuntimeError(f"HTTP {r.status_code} {r.text[:200]}")
    ct = r.headers.get("content-type", "")
    if ct.startswith("image/"):
        raw = r.content
    else:
        js = r.json()
        res = js.get("result", js)
        raw = base64.b64decode(res["image"] if isinstance(res, dict) else res)
    return Image.open(io.BytesIO(raw)).convert("RGB")


def _once(prompt, style_idx=0):
    acc, tok = (os.environ.get("CLOUDFLARE_ACCOUNT_ID") or "").strip(), (os.environ.get("CLOUDFLARE_API_TOKEN") or "").strip()
    if not acc or not tok:
        print("[images] Cloudflare 키 없음")
        return None
    full = f"{prompt}. {STYLES[style_idx % len(STYLES)]}. {RULES}"[:2000]
    for model in MODELS:
        if model in _dead:
            continue
        for attempt in (1, 2):
            try:
                return _call(model, full, acc, tok)
            except Exception as e:
                msg = str(e)
                print(f"[images] {model.split('/')[-1]} 실패 {attempt}/2: {msg[:200]}")
                if any(k in msg for k in ("HTTP 4", "quota", "limit")):
                    _dead.add(model)  # 한도·권한 문제면 다음 모델로
                    break
    return None
