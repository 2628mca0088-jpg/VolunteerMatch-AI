from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from app.database.session import get_db
from app.core.deps import get_current_user, require_roles
from app.models.models import User, UserRole, VolunteerProfile, Opportunity, Application
from app.services.matching.engine import compute_match
from app.services.ai.service import ai_service

router = APIRouter(prefix="/matching", tags=["matching"])

def _vol_payload(user, v):
    return {"skills":[vs.skill.name for vs in v.skills],"interests":[vi.interest.name for vi in v.interests],"availability_days":[a.day_of_week for a in v.availability],"availability_type":v.availability_type,"experience_level":v.experience_level,"city":user.city,"preferred_work_mode":v.preferred_work_mode}

def _opp_payload(o):
    return {"id":o.id,"title":o.title,"required_skills":[s.strip() for s in (o.required_skills or "").split(",") if s.strip()],"preferred_skills":[s.strip() for s in (o.preferred_skills or "").split(",") if s.strip()],"cause_category":o.cause_category,"description":o.description,"start_day":o.start_date.strftime("%A") if o.start_date else None,"end_day":o.end_date.strftime("%A") if o.end_date else None,"experience_required":o.experience_required,"city":o.city or o.location,"location":o.location,"work_mode":o.work_mode}

@router.get("/recommendations")
def recommendations(limit: int = 10, db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.volunteer))):
    v = db.query(VolunteerProfile).filter(VolunteerProfile.user_id == current_user.id).first()
    if not v: raise HTTPException(status_code=404, detail="Volunteer profile not found")
    vp = _vol_payload(current_user, v)
    opps = db.query(Opportunity).options(joinedload(Opportunity.ngo)).filter(Opportunity.is_published == True).all()
    applied_ids = {a.opportunity_id for a in db.query(Application).filter(Application.volunteer_id == v.id).all()}
    results = []
    for o in opps:
        op = _opp_payload(o)
        m = ai_service.rank_and_explain(vp, op)
        results.append({"opportunity_id":o.id,"title":o.title,"ngo_name":o.ngo.organization_name if o.ngo else None,"cause_category":o.cause_category,"city":o.city or o.location,"location":o.location,"work_mode":o.work_mode,"start_date":o.start_date,"end_date":o.end_date,"required_skills":op["required_skills"],"volunteers_required":o.volunteers_required,"match_score":m["score"],"breakdown":m["breakdown"],"explanation":m["explanation"],"suggestions":m["suggestions"],"details":m["details"],"already_applied":o.id in applied_ids})
    results.sort(key=lambda x: x["match_score"], reverse=True)
    return results[:limit]

@router.get("/opportunities/{opp_id}")
def match_for_opportunity(opp_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    opp = db.query(Opportunity).options(joinedload(Opportunity.ngo)).filter(Opportunity.id == opp_id).first()
    if not opp: raise HTTPException(status_code=404, detail="Opportunity not found")
    if current_user.role == UserRole.volunteer:
        v = db.query(VolunteerProfile).filter(VolunteerProfile.user_id == current_user.id).first()
        m = ai_service.rank_and_explain(_vol_payload(current_user, v), _opp_payload(opp))
        return {"opportunity_id": opp.id, **m}
    apps = db.query(Application).options(joinedload(Application.volunteer).joinedload(VolunteerProfile.user)).filter(Application.opportunity_id == opp_id).all()
    ranked = []
    for a in apps:
        vol = a.volunteer; user = vol.user
        m = compute_match(_vol_payload(user, vol), _opp_payload(opp))
        ranked.append({"application_id":a.id,"volunteer_id":vol.id,"volunteer_name":user.full_name,"volunteer_email":user.email,"city":user.city,"skills":[vs.skill.name for vs in vol.skills],"experience_level":vol.experience_level,"status":a.status.value,"match_score":m["score"],"breakdown":m["breakdown"],"explanation":m["explanation"]})
    ranked.sort(key=lambda x: x["match_score"], reverse=True)
    return {"opportunity_id": opp.id, "title": opp.title, "ranked_applicants": ranked}
