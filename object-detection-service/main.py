from fastapi import FastAPI, UploadFile, File
from transformers import pipeline
from PIL import Image
import io
import httpx
import os

app = FastAPI()

# Using YOLOS as it is fast and suitable for generic object detection
detector = pipeline("object-detection", model="hustvl/yolos-small")

INVENTORY_SVC_URL = os.getenv(
    "INVENTORY_SERVICE_URL", "http://inventory-service:8000/inventory/update"
)


@app.post("/detect")
async def detect_objects(file: UploadFile = File(...)):
    image_bytes = await file.read()
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")

    results = detector(image)

    detected_counts = {}
    for res in results:
        label = res["label"]
        if res["score"] > 0.8:
            detected_counts[label] = detected_counts.get(label, 0) + 1

    async with httpx.AsyncClient() as client:
        try:
            await client.post(INVENTORY_SVC_URL, json={"items": detected_counts})
        except httpx.RequestError as exc:
            print(f"Failed to update inventory: {exc}")

    return {"raw_detections": results, "aggregated_update": detected_counts}
