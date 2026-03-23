from typing import List, Dict

def generate_video_fingerprint(video_path: str) -> List[str]:
    """Mocks Dev 1's function"""
    return [f"hash_{video_path}_1", f"hash_{video_path}_2"]

def generate_audio_fingerprint(video_path: str) -> List[float]:
    """Mocks Dev 1's function"""
    return [0.1, 0.2, 0.3]

def embed_watermark(video_path: str, user_id: int) -> str:
    """Mocks Dev 1's function"""
    return f"{video_path}_watermarked_{user_id}.mp4"

def extract_watermark(video_path: str) -> int:
    """Mocks Dev 1's function"""
    return 1 # Returns mocked user_id 1

def detect_match(video_path: str, db_fingerprints: List[dict]) -> Dict:
    """Mocks Dev 1's function"""
    return {
        "video_id": 1,
        "confidence": 0.95
    }
