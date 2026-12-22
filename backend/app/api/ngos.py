from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from app.database.session import get_db
from app.core.deps import require_roles
from app.models.models import User, UserRole, NGOProfile, Opportunity, Application, ApplicationStatus, VolunteerProfile, Notification, ParticipationRecord, Event
from app.services.matching.engine import compute_match

router = APIRouter(prefix="/ngos", tags=["ngos"])

def _get_ngo(db, user):
    ngo = db.query(NGOProfile).filter(NGOProfile.user_id == user.id).first()
    if not ngo: raise HTTPException(status_code=404, detail="NGO profile not found")
    return ngo

@router.get("/me/profile")
def my_ngo_profile(db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.ngo))):
    ngo = _get_ngo(db, current_user)
    return {"id":ngo.id,"user_id":current_user.id,"full_name":current_user.full_name,"email":current_user.email,"phone":current_user.phone,"city":current_user.city,"organization_name":ngo.organization_name,"description":ngo.description,"organization_type":ngo.organization_type,"website":ngo.website,"verification_status":ngo.verification_status}

@router.put("/me/profile")
def update_ngo_profile(payload: dict, db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.ngo))):
    ngo = _get_ngo(db, current_user)
    for f in ["full_name","phone","city"]:
        if f in payload and payload[f] is not None: setattr(current_user,f,payload[f])
    for f in ["organization_name","description","organization_type","website"]:
        if f in payload and payload[f] is not None: setattr(ngo,f,payload[f])
    db.commit(); return {"ok":True}

@router.get("/dashboard")
def ngo_dashboard(db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.ngo))):
    ngo = _get_ngo(db, current_user)
    opps = db.query(Opportunity).filter(Opportunity.ngo_id == ngo.id).all()
    opp_ids = [o.id for o in opps]
    apps = db.query(Application).filter(Application.opportunity_id.in_(opp_ids)).all() if opp_ids else []
    pending = sum(1 for a in apps if a.status == ApplicationStatus.pending)
    accepted = sum(1 for a in apps if a.status == ApplicationStatus.accepted)
    active_volunteers = len({a.volunteer_id for a in apps if a.status == ApplicationStatus.accepted})
    events = db.query(Event).filter(Event.ngo_id == ngo.id).count()
    completed = db.query(ParticipationRecord).filter(ParticipationRecord.ngo_id == ngo.id).count()
    hours = sum(r.hours for r in db.query(ParticipationRecord).filter(ParticipationRecord.ngo_id == ngo.id).all())
    return {"organization_name":ngo.organization_name,"verification_status":ngo.verification_status,"total_opportunities":len(opps),"published_opportunities":sum(1 for o in opps if o.is_published),"total_applications":len(apps),"pending_applications":pending,"accepted_applications":accepted,"active_volunteers":active_volunteers,"total_events":events,"completed_activities":completed,"total_volunteer_hours":hours}

@router.get("/opportunities")
def my_opportunities(db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.ngo))):
    ngo = _get_ngo(db, current_user)
    opps = db.query(Opportunity).options(joinedload(Opportunity.applications)).filter(Opportunity.ngo_id == ngo.id).order_by(Opportunity.created_at.desc()).all()
    return [{"id":o.id,"title":o.title,"cause_category":o.cause_category,"city":o.city or o.location,"work_mode":o.work_mode,"start_date":o.start_date,"end_date":o.end_date,"volunteers_required":o.volunteers_required,"is_published":o.is_published,"applications_count":len(o.applications),"accepted_count":sum(1 for a in o.applications if a.status==ApplicationStatus.accepted),"created_at":o.created_at} for o in opps]

@router.get("/applications")
def ngo_applications(opportunity_id: int | None = None, status: str | None = None, db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.ngo))):
    ngo = _get_ngo(db, current_user)
    opp_ids = [o.id for o in db.query(Opportunity).filter(Opportunity.ngo_id == ngo.id).all()]
    if not opp_ids: return []
    q = db.query(Application).options(joinedload(Application.volunteer).joinedload(VolunteerProfile.user), joinedload(Application.opportunity)).filter(Application.opportunity_id.in_(opp_ids))
    if opportunity_id: q = q.filter(Application.opportunity_id == opportunity_id)
    if status: q = q.filter(Application.status == status)
    apps = q.order_by(Application.created_at.desc()).all()
    out = []
    for a in apps:
        vol=a.volunteer; user=vol.user if vol else None; opp=a.opportunity
        vp={"skills":[vs.skill.name for vs in vol.skills] if vol else [],"interests":[vi.interest.name for vi in vol.interests] if vol else [],"availability_days":[s.day_of_week for s in vol.availability] if vol else [],"availability_type":vol.availability_type if vol else None,"experience_level":vol.experience_level if vol else None,"city":user.city if user else None,"preferred_work_mode":vol.preferred_work_mode if vol else None}
        op_payload={"required_skills":[s.strip() for s in (opp.required_skills or "").split(",") if s.strip()],"preferred_skills":[s.strip() for s in (opp.preferred_skills or "").split(",") if s.strip()],"cause_category":opp.cause_category,"description":opp.description,"start_day":opp.start_date.strftime("%A") if opp.start_date else None,"end_day":opp.end_date.strftime("%A") if opp.end_date else None,"experience_required":opp.experience_required,"city":opp.city or opp.location,"work_mode":opp.work_mode}
        m = compute_match(vp, op_payload)
        out.append({"id":a.id,"opportunity_id":a.opportunity_id,"opportunity_title":opp.title if opp else None,"volunteer_id":a.volunteer_id,"volunteer_name":user.full_name if user else None,"volunteer_email":user.email if user else None,"volunteer_city":user.city if user else None,"skills":vp["skills"],"experience_level":vp["experience_level"],"status":a.status.value,"message":a.message,"match_score":m["score"],"match_explanation":m["explanation"],"match_breakdown":m["breakdown"],"created_at":a.created_at})
    out.sort(key=lambda x: (x["match_score"] or 0), reverse=True)
    return out

@router.post("/applications/{app_id}/status")
def update_application_status(app_id: int, payload: dict, db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.ngo))):
    ngo = _get_ngo(db, current_user)
    app = db.query(Application).options(joinedload(Application.opportunity), joinedload(Application.volunteer).joinedload(VolunteerProfile.user)).filter(Application.id == app_id).first()
    if not app or app.opportunity.ngo_id != ngo.id: raise HTTPException(status_code=404, detail="Application not found")
    new_status = payload.get("status")
    if new_status not in ("accepted","rejected","pending"): raise HTTPException(status_code=400, detail="Invalid status")
    app.status = ApplicationStatus(new_status)
    vol_user = app.volunteer.user
    db.add(Notification(user_id=vol_user.id, type=f"application_{new_status}", title=f"Application {new_status}", message=f"Your application for '{app.opportunity.title}' was {new_status}.", link="/volunteer/applications"))
    db.commit(); return {"ok":True, "status":new_status}

@router.get("/volunteers")
def ngo_volunteers(db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.ngo))):
    ngo = _get_ngo(db, current_user)
    opp_ids = [o.id for o in db.query(Opportunity).filter(Opportunity.ngo_id == ngo.id).all()]
    if not opp_ids: return []
    apps = db.query(Application).options(joinedload(Application.volunteer).joinedload(VolunteerProfile.user)).filter(Application.opportunity_id.in_(opp_ids), Application.status == ApplicationStatus.accepted).all()
    seen = {}
    for a in apps:
        v=a.volunteer; u=v.user
        if v.id not in seen: seen[v.id]={"volunteer_id":v.id,"name":u.full_name,"email":u.email,"city":u.city,"skills":[s.skill.name for s in v.skills],"applications_accepted":0}
        seen[v.id]["applications_accepted"] += 1
    return list(seen.values())
