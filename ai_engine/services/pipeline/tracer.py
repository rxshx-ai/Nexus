from ..watermark.dct_extract import extract_watermark

def trace_leak(video_path: str) -> int:
    """
    Extracts watermark and returns the user_id of the leaker.
    """
    return extract_watermark(video_path)
