import numpy as np

def _hamming_distance(hash1: str, hash2: str) -> int:
    try:
        val1 = int(hash1, 16)
        val2 = int(hash2, 16)
        x = val1 ^ val2
        return bin(x).count('1')
    except ValueError:
        return 64 # Max distance on failure

def video_similarity(hashes1: list, hashes2: list) -> float:
    if not hashes1 or not hashes2:
        return 0.0
    
    total_score = 0
    for h1 in hashes1:
        min_dist = min(_hamming_distance(h1, h2) for h2 in hashes2)
        score = max(0.0, 1.0 - (min_dist / 64.0)) # 64 bits = max distance
        total_score += score
        
    return float(total_score / len(hashes1))

def audio_similarity(fp1: list, fp2: list) -> float:
    if not fp1 or not fp2 or len(fp1) != len(fp2):
        return 0.0
        
    v1 = np.array(fp1)
    v2 = np.array(fp2)
    
    norm1 = np.linalg.norm(v1)
    norm2 = np.linalg.norm(v2)
    
    if norm1 == 0 or norm2 == 0:
        return 0.0
        
    similarity = np.dot(v1, v2) / (norm1 * norm2)
    return float(max(0.0, similarity))

def match_fingerprints(fp_test: dict, fp_db: dict) -> float:
    """ Computes hybrid similarity logic. """
    v_score = video_similarity(fp_test.get("video_hashes", []), fp_db.get("video_hashes", []))
    a_score = audio_similarity(fp_test.get("audio_fp", []), fp_db.get("audio_fp", []))
    
    # Weights defined in the specification
    return 0.6 * v_score + 0.4 * a_score
