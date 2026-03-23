from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from app.db import database, models
import json
import shutil

import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

from ai_engine import (
    generate_video_fingerprint,
    generate_audio_fingerprint,
    embed_watermark,
    extract_watermark,
    detect_match,
    generate_insights
)

router = APIRouter()

@router.post("/upload_original")
async def upload_original(file: UploadFile = File(...), db: Session = Depends(database.get_db)):
    os.makedirs("uploads", exist_ok=True)
    video_path = f"uploads/{file.filename}"
    with open(video_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    v_fp = generate_video_fingerprint(video_path)
    a_fp = generate_audio_fingerprint(video_path)
    
    combined_fp = {
        "video_hashes": v_fp,
        "audio_fp": a_fp
    }
    
    db_video = models.Video(name=video_path, fingerprint=json.dumps(combined_fp))
    db.add(db_video)
    db.commit()
    db.refresh(db_video)
    
    return {"message": "Original video successfully processed", "video_id": db_video.id}


@router.post("/distribute_with_watermark")
async def distribute_with_watermark(video_id: int, user_id: int, db: Session = Depends(database.get_db)):
    video = db.query(models.Video).filter(models.Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
        
    watermarked_path = embed_watermark(video.name, user_id)
    
    # Store distribution
    dist = models.Distribution(
        video_id=video_id,
        user_id=user_id,
        watermark_id=f"wm_{user_id}_{video_id}"
    )
    db.add(dist)
    db.commit()
    db.refresh(dist)
    
    try:
        from app.blockchain.scripts.deploy import w3_client
        bc_info = w3_client.log_distribution(video_id, user_id, f"wm_{user_id}_{video_id}")
        tx_hash = bc_info["tx_hash"] if bc_info else None
    except Exception as e:
        print(f"Blockchain warn: {e}")
        tx_hash = None
    
    return {"message": "Video marked and distributed", "file_path": watermarked_path, "tx_hash": tx_hash}

@router.post("/check_piracy")
async def check_piracy(file: UploadFile = File(...), db: Session = Depends(database.get_db)):
    os.makedirs("uploads", exist_ok=True)
    video_path = f"uploads/{file.filename}"
    with open(video_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Retrieve all fingerprints
    all_videos = db.query(models.Video).all()
    fingerprints = {v.id: json.loads(v.fingerprint) for v in all_videos}
    
    detection = detect_match(video_path, fingerprints)
    
    user_id = -1
    
    if detection and detection.get("video_id") is not None:
        user_id = extract_watermark(video_path)
        
        # log detection
        db_detection = models.Detection(
            video_id=detection["video_id"],
            user_id=user_id,
            confidence=detection["confidence"]
        )
        db.add(db_detection)
        db.commit()
        
        try:
            from app.blockchain.scripts.deploy import w3_client
            bc_info = w3_client.log_leak(detection["video_id"], user_id)
            tx_hash = bc_info["tx_hash"] if bc_info else None
            block_number = bc_info["block_number"] if bc_info else None
            c_addr = w3_client.contract_address
        except Exception as e:
            print(f"Blockchain warn: {e}")
            tx_hash = None
            block_number = None
            c_addr = None

    return {
        "detection_result": detection, 
        "leaker_user_id": user_id,
        "blockchain": {"tx_hash": tx_hash, "block_number": block_number, "contract": c_addr} if tx_hash else None
    }

@router.post("/trace_source")
async def trace_source(file: UploadFile = File(...), db: Session = Depends(database.get_db)):
    os.makedirs("uploads", exist_ok=True)
    video_path = f"uploads/{file.filename}"
    with open(video_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    user_id = extract_watermark(video_path)
    return {"user_id": user_id}

@router.get("/insights")
async def fetch_insights(db: Session = Depends(database.get_db)):
    detections = db.query(models.Detection).all()
    # Format detections for real AI Engine
    formatted_detections = [
        {
            "confidence": d.confidence,
            "user_id": d.user_id,
            "timestamp": d.timestamp
        } for d in detections
    ]
    return generate_insights(formatted_detections)
