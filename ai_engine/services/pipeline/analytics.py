from collections import defaultdict, Counter
from datetime import datetime
from typing import List, Dict, Any

def estimate_views(similarity_score: float) -> int:
    """Estimates views based on similarity score."""
    if similarity_score > 0.9:
        return 10000
    elif similarity_score > 0.7:
        return 3000
    else:
        return 500

def estimate_revenue_loss(views: int, price: float = 15.0, conversion: float = 0.3) -> float:
    """Estimates the dollar revenue lost."""
    return views * price * conversion

def total_reach(detections: List[Dict[str, Any]]) -> int:
    """Aggregates total estimated reach."""
    return sum(estimate_views(d.get("confidence", 0.0)) for d in detections)

def total_loss(detections: List[Dict[str, Any]]) -> float:
    """Aggregates total estimated revenue loss."""
    total = 0.0
    for d in detections:
        views = estimate_views(d.get("confidence", 0.0))
        total += estimate_revenue_loss(views)
    return total

def piracy_over_time(detections: List[Dict[str, Any]]) -> Dict[str, int]:
    """Returns a timeline of piracy incidents."""
    timeline = defaultdict(int)
    for d in detections:
        ts = d.get("timestamp")
        if isinstance(ts, datetime):
            day = ts.date().isoformat()
            timeline[day] += 1
        elif isinstance(ts, str):
            day = ts.split('T')[0] if 'T' in ts else ts.split(' ')[0]
            timeline[day] += 1
            
    return dict(timeline)

def leak_by_distributor(detections: List[Dict[str, Any]]) -> Dict[int, int]:
    """Counts leaks by user_id."""
    return dict(Counter(d.get("user_id") for d in detections if "user_id" in d))

def distributor_efficiency(user_id: int, total_distributed: int, detections: List[Dict[str, Any]]) -> float:
    """Calculates efficiency score for a specific distributor."""
    if total_distributed <= 0:
        return 0.0
    leaks = sum(1 for d in detections if d.get("user_id") == user_id)
    return max(0.0, 1.0 - (leaks / total_distributed))

def leak_delay(distribution_time: datetime, leak_time: datetime) -> float:
    """Time taken to leak after distribution (in hours)."""
    return (leak_time - distribution_time).total_seconds() / 3600.0

def generate_insights(detections: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Generates the full analytics report.
    Expected 'detections' items: {"confidence": float, "user_id": int, "timestamp": datetime}
    """
    reach = total_reach(detections)
    loss = total_loss(detections)
    leaks = leak_by_distributor(detections)
    timeline = piracy_over_time(detections)
    
    return {
        "estimated_pirated_views": reach,
        "estimated_loss": loss,
        "top_leakers": leaks,
        "timeline": timeline
    }
