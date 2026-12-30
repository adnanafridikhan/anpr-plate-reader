"""A small web API + page: upload a photo, get the plate text back."""

from __future__ import annotations

import base64
import threading
import time
from pathlib import Path

import cv2
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse

from .imageio import MAX_BYTES, BadImage, decode_image
from .reader import PlateReader, annotate
from .uae import parse_uae

STATIC = Path(__file__).parent / "static"


def create_app(reader: PlateReader | None = None) -> FastAPI:
    app = FastAPI(title="ANPR plate reader", version="1.0")
    state: dict = {"reader": reader}
    lock = threading.Lock()

    def get_reader() -> PlateReader:
        with lock:
            if state["reader"] is None:
                state["reader"] = PlateReader()
            return state["reader"]

    @app.get("/api/health")
    def health():
        return {"status": "ok", "modelLoaded": state["reader"] is not None}

    @app.post("/api/read")
    async def read_plate(file: UploadFile = File(...)):
        if not (file.content_type or "").startswith("image/"):
            raise HTTPException(400, "Please upload an image file (JPG or PNG).")
        data = await file.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise HTTPException(413, f"The image is bigger than {MAX_BYTES // (1024 * 1024)} MB.")
        try:
            img = decode_image(data)
        except BadImage as err:
            raise HTTPException(400, str(err)) from err

        started = time.perf_counter()
        plates = get_reader().read(img)
        took_ms = round((time.perf_counter() - started) * 1000)

        shown = annotate(img, plates)
        scale = 1100 / max(shown.shape[:2])
        if scale < 1:
            shown = cv2.resize(shown, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
        ok, jpg = cv2.imencode(".jpg", shown, [cv2.IMWRITE_JPEG_QUALITY, 85])
        image_url = "data:image/jpeg;base64," + base64.b64encode(jpg.tobytes()).decode() if ok else None
        return {
            "tookMs": took_ms,
            "count": len(plates),
            "message": ("No number plate found. Try a clearer photo where the plate is large and straight."
                        if not plates else
                        "Plate read." if all(p.status == "read" for p in plates)
                        else "Plate found but some characters are uncertain. Check the text."),
            "plates": [{**p.to_dict(), "uae": parse_uae(p.text).to_dict()} for p in plates],
            "annotatedImage": image_url,
        }

    @app.get("/")
    def page():
        return FileResponse(STATIC / "index.html")

    return app


app = create_app()
