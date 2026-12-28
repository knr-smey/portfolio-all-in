"""Background remover: a small AI model (ISNet) that recognises the subject. Runs here, on the CPU.

POST /remove-bg with the raw image bytes as the body (PNG, JPEG or WebP).
Returns the cut-out as a transparent PNG, the same size as the image received.
The browser uses it as a mask for the full-size photo, so uploads stay small and fast.

How it works:
1. The model gives every pixel a score: 0 = background, 1 = subject.
2. Clean-up: faint leftovers become fully clear, near-solid areas fully solid.
3. Edge pixels are a mix of subject and background colour. The background's share is taken out,
   so there is no coloured line around the subject.

The model file is downloaded when the Docker image is built (see Dockerfile).
"""

import os
from functools import lru_cache
from threading import Lock, Thread

import cv2
import numpy as np
import onnxruntime as ort
from fastapi import APIRouter, HTTPException, Request, Response
from fastapi.concurrency import run_in_threadpool

MAX_BYTES = 5 * 1024 * 1024  # the site sends ~1024px JPEGs, far below this
MODEL_PATH = os.environ.get("REMOVE_BG_MODEL", "/models/isnet-general-use.onnx")
MODEL_SIZE = 1024  # the model only accepts 1024 x 1024
CLEAR_BELOW, SOLID_ABOVE = 0.1, 0.9

router = APIRouter()
one_at_a_time = Lock()  # each photo needs a lot of memory, so extra requests wait their turn


@lru_cache(maxsize=1)
def load_model() -> ort.InferenceSession:
    """Loaded once, then kept in memory."""
    options = ort.SessionOptions()
    options.enable_cpu_mem_arena = False  # give memory back after each photo
    options.intra_op_num_threads = min(4, os.cpu_count() or 1)
    return ort.InferenceSession(MODEL_PATH, options, providers=["CPUExecutionProvider"])


def warm_up() -> None:
    with one_at_a_time:
        load_model()


# Load the model when the server starts, without delaying it, so the first visitor doesn't wait
Thread(target=warm_up, daemon=True).start()


def find_subject(image: np.ndarray) -> np.ndarray:
    """How much each pixel belongs to the subject, from 0 to 1."""
    h, w = image.shape[:2]
    rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    rgb = cv2.resize(rgb, (MODEL_SIZE, MODEL_SIZE), interpolation=cv2.INTER_AREA)
    pixels = rgb.astype(np.float32) / 255 - 0.5
    with one_at_a_time:
        model = load_model()
        scores = model.run(None, {model.get_inputs()[0].name: pixels.transpose(2, 0, 1)[None]})[0][0, 0]

    low, high = float(scores.min()), float(scores.max())
    scores = (scores - low) / max(high - low, 1e-6)
    alpha = cv2.resize(scores, (w, h), interpolation=cv2.INTER_LINEAR)
    return np.clip((alpha - CLEAR_BELOW) / (SOLID_ABOVE - CLEAR_BELOW), 0, 1)


def subject_colors(image: np.ndarray, alpha: np.ndarray) -> np.ndarray:
    """The photo with the background colour taken out of the soft edges ("blur fusion" estimation)."""
    photo = image.astype(np.float32) / 255
    a = alpha[:, :, None]
    front = back = photo
    for size in (91, 7):  # rough colours from a wide area first, then close by
        blur = lambda x: cv2.blur(x, (size, size))  # noqa: E731
        near_front = blur(front * a) / (blur(alpha)[:, :, None] + 1e-5)
        near_back = blur(back * (1 - a)) / (blur(1 - alpha)[:, :, None] + 1e-5)
        front = np.clip(near_front + a * (photo - a * near_front - (1 - a) * near_back), 0, 1)
        back = near_back
    return (front * 255).round().astype(np.uint8)


def cut_out(body: bytes) -> bytes:
    image = cv2.imdecode(np.frombuffer(body, np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise HTTPException(415, "Could not read that image.")
    alpha = find_subject(image)
    result = np.dstack([subject_colors(image, alpha), (alpha * 255).round().astype(np.uint8)])
    ok, png = cv2.imencode(".png", result)
    if not ok:
        raise HTTPException(500, "Could not create the cut-out.")
    return png.tobytes()


@router.post("/remove-bg")
async def remove_bg(request: Request) -> Response:
    body = await request.body()
    if not body:
        raise HTTPException(400, "No image received.")
    if len(body) > MAX_BYTES:
        raise HTTPException(413, "Image is too big.")
    # A worker thread, so other requests (e.g. video progress checks) keep being answered meanwhile
    return Response(await run_in_threadpool(cut_out, body), media_type="image/png")
