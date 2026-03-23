from fastapi.testclient import TestClient
from app.main import app
from app.db import models, database
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import cv2
import numpy as np
import os

# Setup mock video
def create_sample_video(filename="demo_video.mp4"):
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(filename, fourcc, 25.0, (640, 480))
    for i in range(10):
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        color = (0, 255, 0)
        cv2.rectangle(frame, (i*5, 200), (i*5+50, 250), color, -1)
        out.write(frame)
    out.release()

create_sample_video("demo_video.mp4")

# Test client
client = TestClient(app)

print("--- 1. Testing Upload Original (REAL AI) ---")
response = client.post("/upload_original", params={"video_path": "demo_video.mp4", "name": "demo_video.mp4"})
print("Response:", response.json())
video_id = response.json()["video_id"]

print("\n--- 2. Testing Distribute with Watermark (REAL AI) ---")
response = client.post("/distribute_with_watermark", params={"video_id": f"{video_id}", "user_id": "42"})
print("Response:", response.json())
watermarked_path = response.json()["file_path"]

print("\n--- 3. Testing Check Piracy (REAL AI) ---")
# Simulate leaker uploading their watermarked file back into the system
response = client.post("/check_piracy", params={"video_path": watermarked_path})
print("Response:", response.json())

print("\n--- 4. Testing Insights API (REAL ANALYTICS) ---")
response = client.get("/insights")
print("Response:", response.json())
