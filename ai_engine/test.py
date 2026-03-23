import os
import cv2
import numpy as np

# Create a sample test video
def create_sample_video(filename="sample_video.mp4"):
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(filename, fourcc, 25.0, (640, 480))
    for i in range(100):
        # Create a moving rectangle to simulate video
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        color = (0, 255, 0)
        cv2.rectangle(frame, (i*5, 200), (i*5+50, 250), color, -1)
        out.write(frame)
    out.release()
    print(f"Created sample video: {filename}")

if __name__ == "__main__":
    from services.fingerprint.video_fp import generate_video_fingerprint
    from services.fingerprint.audio_fp import generate_audio_fingerprint
    from services.watermark.dct_embed import embed_watermark
    from services.watermark.dct_extract import extract_watermark
    from services.pipeline.detector import detect_match
    
    print("--- 1. Initialization ---")
    original_video = "sample_video.mp4"
    if not os.path.exists(original_video):
        create_sample_video(original_video)
        
    print("\n--- 2. Generating Fingerprints ---")
    print("Generating video fingerprint...")
    video_fp = generate_video_fingerprint(original_video)
    print(f"Video Hashes -> {len(video_fp)} frames extracted.")
    
    print("Generating audio fingerprint...")
    audio_fp = generate_audio_fingerprint(original_video)
    print(f"Audio FP length -> {len(audio_fp)} features extracted.")
    
    db_fingerprints = {
        101: {
            "video_hashes": video_fp,
            "audio_fp": audio_fp
        }
    }
    print("Database fingerprints stored (simulated).")
    
    print("\n--- 3. Distributing with Unique Watermark ---")
    user_id = 42 # Testing with a simple user ID
    print(f"Embedding watermark for user: {user_id}")
    watermarked_video = embed_watermark(original_video, user_id)
    print(f"Watermarked video generated: {watermarked_video}")
    
    print("\n--- 4. Piracy Detection Match ---")
    print("Simulate someone uploading the watermarked video (pirated copy)...")
    match_result = detect_match(watermarked_video, db_fingerprints)
    print(f"Detection Result: {match_result}")
    
    print("\n--- 5. Source Tracing (Watermark Extraction) ---")
    extracted_user_id = extract_watermark(watermarked_video)
    print(f"Extracted User ID from watermark: {extracted_user_id}")
    
    if extracted_user_id == user_id:
        print("SUCCESS: Leaker correctly identified!")
    else:
        print("FAIL: Watermark extraction failed.")
        
    print("\n--- 6. Analytics Engine (Simulation) ---")
    from services.pipeline.analytics import generate_insights, distributor_efficiency
    from datetime import datetime, timedelta
    
    # Simulate a few detection events over time
    base_time = datetime.now()
    simulated_detections = [
        {"confidence": 0.95, "user_id": 42, "timestamp": base_time - timedelta(days=2)},
        {"confidence": 0.82, "user_id": 42, "timestamp": base_time - timedelta(days=1)},
        {"confidence": 0.55, "user_id": 99, "timestamp": base_time - timedelta(hours=12)},
        {"confidence": 0.98, "user_id": 42, "timestamp": base_time},
        {"confidence": match_result["confidence"], "user_id": extracted_user_id, "timestamp": base_time}
    ]
    
    insights = generate_insights(simulated_detections)
    print("Generated Insights:")
    for k, v in insights.items():
        print(f"  {k}: {v}")
        
    total_distributed_for_user_42 = 5
    efficiency = distributor_efficiency(42, total_distributed_for_user_42, simulated_detections)
    print(f"Distributor 42 Efficiency: {efficiency * 100:.1f}%")
