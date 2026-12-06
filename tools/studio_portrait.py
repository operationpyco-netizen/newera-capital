#!/usr/bin/env python3
"""Turn the founder photo into a studio-lit portrait (no face invention).

Pipeline: GrabCut subject isolation -> procedural dark studio backdrop ->
soft key light + rim light -> grade -> square 1:1 crop -> webp.

Run: python3 tools/studio_portrait.py
"""
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

SRC = "/root/.buddy/sessions/8cf042d1e142/files/0e8ec9a3_13715349-b2f2-4d22-9ff8-f8eb6ab56afd-1_all_315.jpg"
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/assets"
FACE = (281, 113, 183, 183)          # x, y, w, h from Haar detection
INK = (11, 15, 20)
PAPER = (244, 241, 234)


def subject_mask(bgr):
    h, w = bgr.shape[:2]
    mask = np.zeros((h, w), np.uint8)
    bgd = np.zeros((1, 65), np.float64)
    fgd = np.zeros((1, 65), np.float64)
    rect = (int(0.08 * w), int(0.05 * h), int(0.78 * w), int(0.90 * h))
    cv2.grabCut(bgr, mask, rect, bgd, fgd, 6, cv2.GC_INIT_WITH_RECT)
    # second pass: refine with the first result
    mask2 = mask.copy()
    mask2[(mask == cv2.GC_PR_BGD)] = cv2.GC_PR_FGD
    cv2.grabCut(bgr, mask2, None, bgd, fgd, 4, cv2.GC_INIT_WITH_MASK)
    fg = np.where((mask2 == cv2.GC_FGD) | (mask2 == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    # keep the largest component, fill holes
    fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(fg, 8)
    if n > 1:
        biggest = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
        fg = np.where(lab == biggest, 255, 0).astype(np.uint8)
    # force the face area to foreground
    x, y, fw, fh = FACE
    fg[y:y + fh, x:x + fw] = 255
    return fg


def backdrop(size, cx, cy):
    """Dark warm studio sweep with a pool of light behind the head."""
    w, h = size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xx - cx) / (w * 0.72)) ** 2 + ((yy - cy) / (h * 0.62)) ** 2)
    d = np.clip(d, 0, 1.6) / 1.6
    t = (1.0 - d) ** 2.1                     # 1 at the pool, 0 at the edges
    near = np.array([58, 46, 40], np.float32)   # warm grey-brown pool
    far = np.array([9, 11, 15], np.float32)     # near black
    img = far[None, None, :] + (near - far)[None, None, :] * t[..., None]
    # faint floor falloff + grain
    img *= (0.92 + 0.08 * t)[..., None]
    rng = np.random.default_rng(7)
    img += rng.normal(0, 2.0, (h, w, 1))
    return np.clip(img, 0, 255).astype(np.uint8)


def build():
    bgr = cv2.imread(SRC)
    h, w = bgr.shape[:2]
    fg = subject_mask(bgr)

    # feathered alpha
    alpha = cv2.GaussianBlur(fg.astype(np.float32) / 255.0, (0, 0), 2.2)
    alpha = np.clip((alpha - 0.12) / 0.76, 0, 1)

    fx, fy, fw, fh = FACE
    cx, cy = fx + fw / 2, fy + fh * 0.62
    bg = backdrop((w, h), cx, cy)

    a3 = alpha[..., None]
    comp = bgr.astype(np.float32) * a3 + bg.astype(np.float32) * (1 - a3)

    # --- lighting ---
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # soft key from upper left
    key = np.exp(-(((xx - (cx - 0.30 * w)) / (0.62 * w)) ** 2 +
                   ((yy - (cy - 0.22 * h)) / (0.70 * h)) ** 2))
    comp *= (0.94 + 0.30 * key)[..., None]
    # shadow side falloff (lower right), 1.0 on the lit side
    shade = 1.0 - 0.26 * np.clip(((xx - cx) / w * 0.75 + (yy - cy) / h * 0.75), 0, 1.3)
    comp *= shade[..., None]

    # rim light along the left contour
    edge = cv2.dilate(fg, np.ones((9, 9), np.uint8)) - cv2.erode(fg, np.ones((9, 9), np.uint8))
    rim = cv2.GaussianBlur(edge.astype(np.float32) / 255.0, (0, 0), 5.0)
    rim = np.roll(rim, 5, axis=1) * alpha
    rimcol = np.array([196, 208, 255], np.float32)[::-1]   # cool rim, BGR
    comp += rim[..., None] * rimcol[None, None, :] * 0.55

    comp = np.clip(comp, 0, 255).astype(np.uint8)

    # --- grade + crop ---
    pil = Image.fromarray(cv2.cvtColor(comp, cv2.COLOR_BGR2RGB))

    S = 760
    left = int(min(max(cx - S / 2, 0), w - S))
    top = int(min(max(fy - 0.40 * fh, 0), h - S))
    pil = pil.crop((left, top, left + S, top + S)).resize((1000, 1000), Image.LANCZOS)

    pil = ImageEnhance.Contrast(pil).enhance(1.06)
    pil = ImageEnhance.Color(pil).enhance(0.90)

    # gentler vignette
    vig = Image.new("L", (1000, 1000), 0)
    ImageDraw.Draw(vig).ellipse([-130, -130, 1130, 1130], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(150))
    dark = ImageEnhance.Brightness(pil).enhance(0.74)
    pil = Image.composite(pil, dark, vig)

    # auto-exposure: put the face at a studio-portrait level
    g = np.asarray(pil.convert("L"), dtype=np.float32)
    face = g[int(0.10 * 1000):int(0.34 * 1000), int(0.37 * 1000):int(0.61 * 1000)]
    cur = float(np.percentile(face, 60)) or 1.0
    gain = float(np.clip(131.0 / cur, 0.9, 2.6))
    pil = pil.point(lambda p: min(255, int((p * gain / 255) ** 0.93 * 255)))
    print("face %.0f -> gain %.2f" % (cur, gain))

    pil = pil.filter(ImageFilter.UnsharpMask(radius=1.3, percent=48, threshold=3))

    color = pil
    color.save(OUT + "/founder-studio-color.webp", "WEBP", quality=88, method=6)

    # duotone to match the site palette
    g = ImageEnhance.Contrast(color.convert("L")).enhance(1.07)
    duo = Image.merge("RGB", (
        g.point(lambda p: int(INK[0] + (PAPER[0] - INK[0]) * p / 255)),
        g.point(lambda p: int(INK[1] + (PAPER[1] - INK[1]) * p / 255)),
        g.point(lambda p: int(INK[2] + (PAPER[2] - INK[2]) * p / 255)),
    ))
    duo.save(OUT + "/founder-studio-duo.webp", "WEBP", quality=88, method=6)

    print("mask fg %.2f  crop %s  -> %s" % (alpha.mean(), (left, top, S), OUT))
    return color, duo, (left, top, S)


if __name__ == "__main__":
    build()
