import librosa
import numpy as np
from typing import List

def generate_audio_fingerprint(video_path: str) -> List[float]:
    """
    Extracts audio and generates a spectral fingerprint using librosa.
    """
    try:
        y, sr = librosa.load(video_path, sr=None, mono=True)
        
        if len(y) == 0:
            return [0.0] * 26
            
        # Compute MFCCs as the audio fingerprint
        mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
        
        # Aggregate the MFCCs across time (mean and variance)
        mfccs_mean = np.mean(mfccs, axis=1)
        mfccs_var = np.var(mfccs, axis=1)
        
        # Combine into a single list
        fingerprint = list(mfccs_mean) + list(mfccs_var)
        
        return [float(x) for x in fingerprint]
    except Exception as e:
        print(f"Warning: Audio fingerprint extraction failed for {video_path}: {e}")
        # Return a neutral/zeroed fingerprint if audio extraction fails (e.g., no audio stream)
        return [0.0] * 26
