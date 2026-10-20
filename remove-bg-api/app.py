"""Background remover API: classic computer vision (OpenCV GrabCut), no AI model.

POST /remove-bg with the raw image bytes as the body (PNG, JPEG or WebP).
Returns a PNG mask the same size as the image whose transparency is the cut-out: solid = keep, clear = remove.
The browser applies the mask to the full-size photo, so uploads stay small and fast.

How it works:
1. Colours along the photo's edges are taken as the background (clustered, so gradients and
   two-tone backdrops work too). Pixels close to those colours are marked "probably background",
   everything else "probably subject".
2. GrabCut refines that guess using colour models + edges between neighbouring pixels.
3. Clean-up: drop small stray blobs, fill small holes, then soften the edge.

Works best with a clear subject on a fairly plain background. Busy backgrounds or hair will be rougher
than an AI tool.
"""

import os

import cv2
import numpy as np
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware

MAX_BYTES = 5 * 1024 * 1024  # Vercel caps request bodies at 4.5 MB; the site sends ~1024px JPEGs
WORK_SIZE = 640  # GrabCut runs at this size: big enough for detail, small enough to be fast
GRABCUT_ITERS = 5
BORDER_CLUSTERS = 4
MIN_CLUSTER_SHARE = 0.12  # an edge colour must cover this much of the border to count as background
BG_DISTANCE = 18.0  # Lab colour distance under which a pixel looks like the background

app = FastAPI(title="Remove background")
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.environ.get(
        "ALLOWED_ORIGINS", "https://raksmey.dev,http://localhost:3000"
    ).split(","),
    allow_methods=["POST"],
    allow_headers=["Content-Type"],
)


def border_pixels(lab: np.ndarray, size: int) -> np.ndarray:
    return np.concatenate(
        [
            lab[:size].reshape(-1, 3),
            lab[-size:].reshape(-1, 3),
            lab[:, :size].reshape(-1, 3),
            lab[:, -size:].reshape(-1, 3),
        ]
    )


def background_distance(lab: np.ndarray, border: np.ndarray) -> np.ndarray:
    """Distance from each pixel to the nearest main edge colour."""
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
    _, labels, centers = cv2.kmeans(
        border, BORDER_CLUSTERS, None, criteria, 3, cv2.KMEANS_PP_CENTERS
    )
    shares = np.bincount(labels.ravel(), minlength=BORDER_CLUSTERS) / len(labels)
    # Small edge clusters are usually the subject touching the frame (shoulders, a table), not background
    main = shares >= MIN_CLUSTER_SHARE
    centers = centers[main] if main.any() else centers[[int(np.argmax(shares))]]
    diff = lab[:, :, None, :] - centers[None, None, :, :]
    return np.sqrt((diff**2).sum(-1)).min(-1)


def initial_mask(lab: np.ndarray) -> np.ndarray:
    h, w = lab.shape[:2]
    edge = max(2, round(min(h, w) * 0.02))
    dist = background_distance(lab, border_pixels(lab, edge))

    mask = np.full((h, w), cv2.GC_PR_FGD, np.uint8)
    mask[dist < BG_DISTANCE] = cv2.GC_PR_BGD
    # Edge pixels that match the background are certainly background
    frame = np.zeros((h, w), bool)
    frame[:edge], frame[-edge:], frame[:, :edge], frame[:, -edge:] = True, True, True, True
    mask[frame & (dist < BG_DISTANCE)] = cv2.GC_BGD
    return mask


def keep_main_shapes(fg: np.ndarray) -> np.ndarray:
    """Keeps the biggest shape and any others at least 5% of its size; fills small holes."""
    count, labels, stats, _ = cv2.connectedComponentsWithStats(fg, connectivity=8)
    if count <= 1:
        return fg
    areas = stats[1:, cv2.CC_STAT_AREA]
    keep = np.flatnonzero(areas >= areas.max() * 0.05) + 1
    fg = np.isin(labels, keep).astype(np.uint8)

    # Holes = background regions not touching the edge and small (keeps real gaps, e.g. between arm and body)
    holes = 1 - fg
    count, labels, stats, _ = cv2.connectedComponentsWithStats(holes, connectivity=4)
    h, w = fg.shape
    for i in range(1, count):
        x, y, bw, bh, area = stats[i]
        touches_edge = x == 0 or y == 0 or x + bw == w or y + bh == h
        if not touches_edge and area < h * w * 0.002:
            fg[labels == i] = 1
    return fg


def cut_mask(image: np.ndarray) -> np.ndarray:
    h, w = image.shape[:2]
    scale = min(1.0, WORK_SIZE / max(h, w))
    small = cv2.resize(image, (round(w * scale), round(h * scale)), interpolation=cv2.INTER_AREA)
    lab = cv2.cvtColor(small, cv2.COLOR_BGR2LAB).astype(np.float32)

    mask = initial_mask(lab)
    if not (mask == cv2.GC_PR_FGD).any() or not np.isin(mask, (cv2.GC_BGD, cv2.GC_PR_BGD)).any():
        # Background and subject look the same: fall back to "subject is in the middle"
        mask[:] = cv2.GC_BGD
        sh, sw = mask.shape
        mask[sh // 20 : sh - sh // 20, sw // 20 : sw - sw // 20] = cv2.GC_PR_FGD

    bgd_model = np.zeros((1, 65), np.float64)
    fgd_model = np.zeros((1, 65), np.float64)
    cv2.grabCut(small, mask, None, bgd_model, fgd_model, GRABCUT_ITERS, cv2.GC_INIT_WITH_MASK)

    fg = np.isin(mask, (cv2.GC_FGD, cv2.GC_PR_FGD)).astype(np.uint8)
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    fg = keep_main_shapes(fg)

    # Soft edge, then scale back up to the uploaded size
    alpha = cv2.GaussianBlur(fg.astype(np.float32) * 255, (5, 5), 0)
    alpha = cv2.resize(alpha, (w, h), interpolation=cv2.INTER_LINEAR)
    return np.clip(alpha, 0, 255).astype(np.uint8)


@app.post("/remove-bg")
async def remove_bg(request: Request) -> Response:
    body = await request.body()
    if not body:
        raise HTTPException(400, "No image received.")
    if len(body) > MAX_BYTES:
        raise HTTPException(413, "Image is too big.")

    image = cv2.imdecode(np.frombuffer(body, np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise HTTPException(415, "Could not read that image.")

    alpha = cut_mask(image)
    mask = np.zeros((*alpha.shape, 4), np.uint8)
    mask[:, :, 3] = alpha
    ok, png = cv2.imencode(".png", mask)
    if not ok:
        raise HTTPException(500, "Could not create the mask.")
    return Response(png.tobytes(), media_type="image/png")


@app.get("/")
def health() -> dict:
    return {"ok": True}
