from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database.session import get_db
from app.core.deps import require_roles
from app.models.models import User, UserRole, VolunteerProfile, NGOProfile, Opportunity, Application, ApplicationStatus, ParticipationRecord

router = APIRouter(prefix="/analytics", tags=["analytics"])

@router.get("/volunteer")
def volunteer_analytics(db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.volunteer))):
    v = db.query(VolunteerProfile).filter(VolunteerProfile.user_id == current_user.id).first()
    records = db.query(ParticipationRecord).filter(ParticipationRecord.volunteer_id == v.id).all()
    by_cause, by_month = {}, {}
    for r in records:
        cause = r.opportunity.cause_category if r.opportunity else "Other"
        by_cause[cause] = by_cause.get(cause, 0) + r.hours
        m = r.date.strftime("%Y-%m"); by_month[m] = by_month.get(m, 0) + r.hours
    apps = db.query(Application).filter(Application.volunteer_id == v.id).all()
    return {"total_hours": sum(r.hours for r in records), "activities_completed": len(records), "applications_total": len(apps), "applications_accepted": sum(1 for a in apps if a.status == ApplicationStatus.accepted), "hours_by_cause": [{"cause":k,"hours":v} for k,v in by_cause.items()], "hours_by_month": [{"month":k,"hours":v} for k,v in sorted(by_month.items())]}

@router.get("/ngo")
def ngo_analytics(db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.ngo))):
    ngo = db.query(NGOProfile).filter(NGOProfile.user_id == current_user.id).first()
    opps = db.query(Opportunity).filter(Opportunity.ngo_id == ngo.id).all()
    opp_ids = [o.id for o in opps]
    apps = db.query(Application).filter(Application.opportunity_id.in_(opp_ids)).all() if opp_ids else []
    records = db.query(ParticipationRecord).filter(ParticipationRecord.ngo_id == ngo.id).all()
    by_cause = {}
    for o in opps: by_cause[o.cause_category] = by_cause.get(o.cause_category, 0) + 1
    by_month = {}
    for a in apps:
        m = a.created_at.strftime("%Y-%m"); by_month[m] = by_month.get(m, 0) + 1
    total=len(apps); accepted=sum(1 for a in apps if a.status==ApplicationStatus.accepted)
    return {"total_opportunities":len(opps),"total_applications":total,"accepted_applications":accepted,"conversion_rate":round((accepted/total*100),1) if total else 0,"total_volunteer_hours":sum(r.hours for r in records),"completed_activities":len(records),"opportunities_by_cause":[{"cause":k,"count":v} for k,v in by_cause.items()],"applications_by_month":[{"month":k,"count":v} for k,v in sorted(by_month.items())]}

@router.get("/admin")
def admin_analytics(db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.admin))):
    cause_rows = db.query(Opportunity.cause_category, func.count(Opportunity.id)).group_by(Opportunity.cause_category).all()
    return {"total_users":db.query(User).count(),"total_volunteers":db.query(User).filter(User.role==UserRole.volunteer).count(),"total_ngos":db.query(User).filter(User.role==UserRole.ngo).count(),"total_opportunities":db.query(Opportunity).count(),"total_applications":db.query(Application).count(),"accepted_applications":db.query(Application).filter(Application.status==ApplicationStatus.accepted).count(),"total_volunteer_hours":float(db.query(func.coalesce(func.sum(ParticipationRecord.hours),0)).scalar() or 0),"popular_causes":[{"cause":c,"count":n} for c,n in cause_rows],"user_growth":[]}
