import cv2
import numpy as np
from typing import List

def _compute_phash(img: np.ndarray) -> str:
    """Computes a basic perceptual hash (pHash) using OpenCV DCT."""
    # Resize to 32x32
    img_resized = cv2.resize(img, (32, 32))
    img_float = np.float32(img_resized)
    
    # Compute DCT
    dct = cv2.dct(img_float)
    
    # Keep top-left 8x8 (lowest frequencies), excluding the DC component
    dct_low_freq = dct[0:8, 0:8]
    median = np.median(dct_low_freq[1:]) # exclude DC component [0,0] from median for better discrimination
    
    # Construct 64-bit hash
    hash_bits = dct_low_freq > median
    
    # Convert to hex string
    hash_int = 0
    for i, bit in enumerate(hash_bits.flatten()):
        if bit:
            hash_int |= (1 << (63 - i))
            
    return f"{hash_int:016x}"

def generate_video_fingerprint(video_path: str) -> List[str]:
    """
    Extracts frames (e.g., 1 frame per second to simulate I-frames)
    and generates perceptual hashes (pHash).
    """
    hashes = []
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"Error opening video {video_path}")
        return hashes
        
    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps == 0 or np.isnan(fps):
        fps = 25.0 # fallback
        
    frame_interval = max(1, int(fps)) # Simulate extracting keyframes
    
    frame_idx = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
            
        if frame_idx % frame_interval == 0:
            gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            h = _compute_phash(gray_frame)
            hashes.append(h)
            
        frame_idx += 1
        
    cap.release()
    return hashes
