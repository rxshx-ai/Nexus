from typing import Dict, Any
from ..fingerprint.video_fp import generate_video_fingerprint
from ..fingerprint.audio_fp import generate_audio_fingerprint
from ..fingerprint.matcher import match_fingerprints

def detect_match(video_path: str, db_fingerprints: Dict[int, Dict[str, Any]]) -> Dict[str, Any]:
    """
    Input: video_path + database fingerprints (dict)
    Db format assumed: {video_id (int): {"video_hashes": [...], "audio_fp": [...]}}
    Output: {"video_id": int, "confidence": float}
    """
    # Extract fingerprints from the test video
    test_fp = {
        "video_hashes": generate_video_fingerprint(video_path),
        "audio_fp": generate_audio_fingerprint(video_path)
    }
    
    best_match_id = None
    best_confidence = 0.0
    
    for vid_id, db_fp in db_fingerprints.items():
        score = match_fingerprints(test_fp, db_fp)
        
        if score > best_confidence:
            best_confidence = score
            best_match_id = vid_id
            
    return {
        "video_id": best_match_id,
        "confidence": best_confidence
    }
