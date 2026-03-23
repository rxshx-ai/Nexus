import cv2
import numpy as np

def extract_watermark(video_path: str) -> int:
    """
    Extracts watermark from the first frame.
    Decode binary -> user_id
    """
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError(f"Could not open video: {video_path}")
        
    ret, frame = cap.read()
    cap.release()
    
    if not ret:
        return -1
        
    return _extract_from_frame(frame)

def _extract_from_frame(frame: np.ndarray) -> int:
    ycrcb = cv2.cvtColor(frame, cv2.COLOR_BGR2YCrCb)
    y_channel = ycrcb[:,:,0].astype(np.float32)
    
    h, w = y_channel.shape
    binary_id = ""
    
    bit_idx = 0
    # Search identically to embed method
    for i in range(0, h - 8, 8):
        for j in range(0, w - 8, 8):
            if bit_idx >= 32:
                break
                
            block = y_channel[i:i+8, j:j+8]
            dct = cv2.dct(block)
            
            val1 = dct[4, 5]
            val2 = dct[5, 4]
            
            # Extract based on magnitude difference
            if val1 > val2:
                binary_id += "1"
            else:
                binary_id += "0"
                
            bit_idx += 1
            
        if bit_idx >= 32:
            break
            
    if len(binary_id) < 32:
        return -1
        
    return int(binary_id, 2)
