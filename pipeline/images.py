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


def _once(prompt, style_idx=0):
    acc, tok = (os.environ.get("CLOUDFLARE_ACCOUNT_ID") or "").strip(), (os.environ.get("CLOUDFLARE_API_TOKEN") or "").strip()
    if not acc or not tok:
        print("[images] Cloudflare 키 없음")
        return None
    full = f"{prompt}. {STYLES[style_idx % len(STYLES)]}. {RULES}"[:2000]
    for attempt, body in enumerate(({"prompt": full, "steps": 8}, {"prompt": full}), 1):
        try:
            r = requests.post(f"https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/{MODEL}",
                              headers={"Authorization": f"Bearer {tok}"}, json=body, timeout=120)
            if not r.ok:
                print(f"[images] 실패 {attempt}/2: HTTP {r.status_code} {r.text[:200]}")
                continue
            ct = r.headers.get("content-type", "")
            raw = r.content if ct.startswith("image/") else base64.b64decode(r.json()["result"]["image"])
            return Image.open(io.BytesIO(raw)).convert("RGB")
        except Exception as e:
            print(f"[images] 실패 {attempt}/2: {str(e)[:200]}")
    return None
