import cv2
import numpy as np
import os
import subprocess

def embed_watermark(video_path: str, user_id: int) -> str:
    """
    Embeds the user_id into the DCT components of the first frame of the video.
    Returns the path to the watermarked video.
    """
    base, ext = os.path.splitext(video_path)
    output_video_path = f"{base}_watermarked_{user_id}{ext}"
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError(f"Could not open video: {video_path}")
        
    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps == 0 or np.isnan(fps):
        fps = 25.0
        
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fourcc = cv2.VideoWriter_fourcc(*'mp4v') # Universal fallback for OpenCV output
        
    temp_video = f"{base}_temp_no_audio.mp4"
    out = cv2.VideoWriter(temp_video, fourcc, fps, (width, height))
    
    frame_idx = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
            
        if frame_idx == 0:
            frame = _embed_in_frame(frame, user_id)
            
        out.write(frame)
        frame_idx += 1
        
    cap.release()
    out.release()
    
    # Attempt to copy audio over using ffmpeg
    try:
        command = [
            "ffmpeg", "-y", "-i", temp_video, "-i", video_path,
            "-c:v", "copy", "-map", "0:v:0", "-map", "1:a:0?",
            "-c:a", "aac", output_video_path
        ]
        # Run ffmpeg silently
        subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    except Exception as e:
        print(f"Warning: ffmpeg audio muxing failed or not available, keeping video only: {e}")
        # If ffmpeg fails, fallback to video-only output
        if os.path.exists(output_video_path):
            os.remove(output_video_path)
        os.rename(temp_video, output_video_path)
        return output_video_path
        
    if os.path.exists(temp_video):
        os.remove(temp_video)
        
    return output_video_path

def _embed_in_frame(frame: np.ndarray, user_id: int) -> np.ndarray:
    """Embeds a 32-bit user_id into frame via DCT."""
    # Work on the Y channel
    ycrcb = cv2.cvtColor(frame, cv2.COLOR_BGR2YCrCb)
    y_channel = ycrcb[:,:,0].astype(np.float32)
    
    # 32-bit binary representation of user_id
    binary_id = format(user_id, '032b')
    h, w = y_channel.shape
    
    bit_idx = 0
    alpha = 50.0 # Embedding strength, higher for robustness against compression
    
    # Embed in 8x8 blocks
    for i in range(0, h - 8, 8):
        for j in range(0, w - 8, 8):
            if bit_idx >= 32:
                break
                
            block = y_channel[i:i+8, j:j+8]
            dct = cv2.dct(block)
            
            # Using mid frequency coordinates (4,5) and (5,4)
            val1 = dct[4, 5]
            val2 = dct[5, 4]
            diff = abs(val1 - val2)
            
            # Modify relationships to encode the bit
            bit = int(binary_id[bit_idx])
            if bit == 1:
                # We want val1 > val2 + alpha
                if val1 <= val2 + alpha:
                    dct[4, 5] += (alpha / 2.0 + diff / 2.0)
                    dct[5, 4] -= (alpha / 2.0 + diff / 2.0)
            else:
                # We want val2 > val1 + alpha
                if val2 <= val1 + alpha:
                    dct[5, 4] += (alpha / 2.0 + diff / 2.0)
                    dct[4, 5] -= (alpha / 2.0 + diff / 2.0)
                    
            y_channel[i:i+8, j:j+8] = cv2.idct(dct)
            bit_idx += 1
            
        if bit_idx >= 32:
            break
            
    # Clip and reconstruct
    ycrcb[:,:,0] = np.clip(y_channel, 0, 255).astype(np.uint8)
    return cv2.cvtColor(ycrcb, cv2.COLOR_YCrCb2BGR)
