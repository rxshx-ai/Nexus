from pyclbr import Function
from app.db.models import Video, Distribution, Detection
from sqlalchemy.orm import Session
from sqlalchemy import func

def get_insights(db: Session):
    total_detections = db.query(Detection).count()
    
    # Calculate estimated reach - placeholder logic
    total_distributions = db.query(Distribution).count()
    estimated_reach = total_distributions * 150 # arbitrary multiplier

    # Estimated loss
    estimated_loss = estimated_reach * 12.5 # assuming $12.5 loss per viewed pirated copy
    
    # Top leakers
    leakers = db.query(Detection.user_id, func.count(Detection.id).label('leaks')) \
        .group_by(Detection.user_id) \
        .order_by(func.count(Detection.id).desc()) \
        .limit(5).all()
        
    top_leakers = {leaker.user_id: leaker.leaks for leaker in leakers}
    
    return {
        "total_piracy": total_detections,
        "estimated_reach": estimated_reach,
        "estimated_loss": estimated_loss,
        "top_leakers": top_leakers,
        "timeline": {} # Timeline logic
    }
