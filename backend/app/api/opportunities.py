from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_
from app.database.session import get_db
from app.core.deps import get_current_user, require_roles
from app.models.models import User, UserRole, Opportunity, NGOProfile, Application, ApplicationStatus, VolunteerProfile, SavedOpportunity, Notification, VolunteerSkill, VolunteerInterest, AvailabilitySlot
from app.schemas.schemas import OpportunityCreate, OpportunityOut, OpportunityUpdate, ApplicationCreate, ApplicationOut
from app.services.matching.engine import compute_match

router = APIRouter(prefix="/opportunities", tags=["opportunities"])


def _opp_to_out(opp: Opportunity, db: Session, current_user: User | None = None) -> OpportunityOut:
    apps_count = len(opp.applications) if opp.applications is not None else 0
    accepted_count = sum(1 for a in opp.applications if a.status == ApplicationStatus.accepted)
    is_saved = False
    my_status = None
    match_score = None
    match_expl = None
    match_breakdown = None
    if current_user and current_user.role == UserRole.volunteer:
        v = db.query(VolunteerProfile).filter(VolunteerProfile.user_id == current_user.id).first()
        if v:
            saved = db.query(SavedOpportunity).filter(SavedOpportunity.volunteer_id == v.id, SavedOpportunity.opportunity_id == opp.id).first()
            is_saved = bool(saved)
            my_app = db.query(Application).filter(Application.volunteer_id == v.id, Application.opportunity_id == opp.id).first()
            if my_app:
                my_status = my_app.status.value
                match_score = my_app.match_score
                match_expl = my_app.match_explanation
    return OpportunityOut(
        id=opp.id,
        ngo_id=opp.ngo_id,
        ngo_name=opp.ngo.organization_name if opp.ngo else None,
        title=opp.title,
        description=opp.description,
        cause_category=opp.cause_category,
        required_skills=[s.strip() for s in (opp.required_skills or "").split(",") if s.strip()],
        preferred_skills=[s.strip() for s in (opp.preferred_skills or "").split(",") if s.strip()],
        volunteers_required=opp.volunteers_required,
        start_date=opp.start_date,
        end_date=opp.end_date,
        start_time=opp.start_time,
        end_time=opp.end_time,
        location=opp.location,
        city=opp.city,
        work_mode=opp.work_mode,
        experience_required=opp.experience_required,
        responsibilities=opp.responsibilities,
        application_deadline=opp.application_deadline,
        duration_label=opp.duration_label,
        is_published=opp.is_published,
        created_at=opp.created_at,
        applications_count=apps_count,
        accepted_count=accepted_count,
        match_score=match_score,
        match_explanation=match_expl,
        match_breakdown=match_breakdown,
        is_saved=is_saved,
        my_application_status=my_status,
    )


@router.get("", response_model=list[OpportunityOut])
def list_opportunities(
    q: str | None = None,
    cause: str | None = None,
    city: str | None = None,
    skill: str | None = None,
    work_mode: str | None = None,
    sort: str = "newest",
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Opportunity).options(joinedload(Opportunity.ngo), joinedload(Opportunity.applications)).filter(Opportunity.is_published == True)
    if q:
        like = f"%{q}%"
        query = query.filter(or_(Opportunity.title.ilike(like), Opportunity.description.ilike(like), Opportunity.location.ilike(like)))
    if cause:
        query = query.filter(Opportunity.cause_category.ilike(f"%{cause}%"))
    if city:
        query = query.filter(or_(Opportunity.city.ilike(f"%{city}%"), Opportunity.location.ilike(f"%{city}%")))
    if work_mode:
        query = query.filter(Opportunity.work_mode == work_mode)
    if skill:
        query = query.filter(or_(Opportunity.required_skills.ilike(f"%{skill}%"), Opportunity.preferred_skills.ilike(f"%{skill}%")))

    opps = query.order_by(Opportunity.created_at.desc()).all()
    results = [_opp_to_out(o, db, current_user) for o in opps]

    # compute match scores for volunteer sorting/display
    if current_user.role == UserRole.volunteer:
        v = db.query(VolunteerProfile).filter(VolunteerProfile.user_id == current_user.id).first()
        if v:
            # load relations
            from sqlalchemy.orm import joinedload as jl
            v = db.query(VolunteerProfile).options(
                jl(VolunteerProfile.skills).jl(VolunteerSkill.skill) if False else joinedload(VolunteerProfile.skills)
            ).filter(VolunteerProfile.id == v.id).first()
            # manual load
            v_skills = [vs.skill.name for vs in v.skills]
            v_interests = [vi.interest.name for vi in v.interests]
            v_days = [a.day_of_week for a in v.availability]
            volunteer_payload = {
                "skills": v_skills,
                "interests": v_interests,
                "availability_days": v_days,
                "availability_type": v.availability_type,
                "experience_level": v.experience_level,
                "city": current_user.city,
                "preferred_work_mode": v.preferred_work_mode,
            }
            for r, o in zip(results, opps):
                opp_payload = {
                    "required_skills": [s.strip() for s in (o.required_skills or "").split(",") if s.strip()],
                    "preferred_skills": [s.strip() for s in (o.preferred_skills or "").split(",") if s.strip()],
                    "cause_category": o.cause_category,
                    "description": o.description,
                    "start_day": o.start_date.strftime("%A") if o.start_date else None,
                    "end_day": o.end_date.strftime("%A") if o.end_date else None,
                    "experience_required": o.experience_required,
                    "city": o.city or o.location,
                    "work_mode": o.work_mode,
                }
                m = compute_match(volunteer_payload, opp_payload)
                r.match_score = m["score"]
                r.match_breakdown = m["breakdown"]
                # keep explanation short on list
                r.match_explanation = m["explanation"][:220]
            if sort == "match":
                results.sort(key=lambda x: (x.match_score or 0), reverse=True)
    return results


@router.get("/{opp_id}", response_model=OpportunityOut)
def get_opportunity(opp_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    opp = db.query(Opportunity).options(joinedload(Opportunity.ngo), joinedload(Opportunity.applications)).filter(Opportunity.id == opp_id).first()
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    out = _opp_to_out(opp, db, current_user)
    # full match explanation for detail
    if current_user.role == UserRole.volunteer:
        v = db.query(VolunteerProfile).filter(VolunteerProfile.user_id == current_user.id).first()
        if v:
            v_skills = [vs.skill.name for vs in v.skills]
            v_interests = [vi.interest.name for vi in v.interests]
            v_days = [a.day_of_week for a in v.availability]
            volunteer_payload = {"skills": v_skills, "interests": v_interests, "availability_days": v_days, "availability_type": v.availability_type, "experience_level": v.experience_level, "city": current_user.city, "preferred_work_mode": v.preferred_work_mode}
            opp_payload = {"required_skills": [s.strip() for s in (opp.required_skills or "").split(",") if s.strip()], "preferred_skills": [s.strip() for s in (opp.preferred_skills or "").split(",") if s.strip()], "cause_category": opp.cause_category, "description": opp.description, "start_day": opp.start_date.strftime("%A") if opp.start_date else None, "end_day": opp.end_date.strftime("%A") if opp.end_date else None, "experience_required": opp.experience_required, "city": opp.city or opp.location, "work_mode": opp.work_mode}
            m = compute_match(volunteer_payload, opp_payload)
            out.match_score = m["score"]
            out.match_breakdown = m["breakdown"]
            out.match_explanation = m["explanation"]
    return out


@router.post("", response_model=OpportunityOut)
def create_opportunity(payload: OpportunityCreate, db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.ngo))):
    ngo = db.query(NGOProfile).filter(NGOProfile.user_id == current_user.id).first()
    if not ngo:
        raise HTTPException(status_code=404, detail="NGO profile not found")
    opp = Opportunity(
        ngo_id=ngo.id,
        title=payload.title,
        description=payload.description,
        cause_category=payload.cause_category,
        required_skills=",".join([s.strip() for s in payload.required_skills if s.strip()]),
        preferred_skills=",".join([s.strip() for s in payload.preferred_skills if s.strip()]),
        volunteers_required=payload.volunteers_required,
        start_date=payload.start_date,
        end_date=payload.end_date,
        start_time=payload.start_time,
        end_time=payload.end_time,
        location=payload.location,
        city=payload.city,
        work_mode=payload.work_mode,
        experience_required=payload.experience_required,
        responsibilities=payload.responsibilities,
        application_deadline=payload.application_deadline,
        duration_label=payload.duration_label,
        is_published=payload.is_published,
    )
    db.add(opp)
    db.commit()
    db.refresh(opp)
    return _opp_to_out(opp, db, current_user)


@router.put("/{opp_id}", response_model=OpportunityOut)
def update_opportunity(opp_id: int, payload: OpportunityUpdate, db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.ngo))):
    ngo = db.query(NGOProfile).filter(NGOProfile.user_id == current_user.id).first()
    opp = db.query(Opportunity).options(joinedload(Opportunity.ngo), joinedload(Opportunity.applications)).filter(Opportunity.id == opp_id, Opportunity.ngo_id == ngo.id).first()
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    data = payload.model_dump(exclude_unset=True)
    for k, v in data.items():
        if k in ("required_skills", "preferred_skills") and isinstance(v, list):
            setattr(opp, k, ",".join([s.strip() for s in v if s.strip()]))
        else:
            setattr(opp, k, v)
    db.commit()
    db.refresh(opp)
    return _opp_to_out(opp, db, current_user)


@router.delete("/{opp_id}")
def delete_opportunity(opp_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.ngo))):
    ngo = db.query(NGOProfile).filter(NGOProfile.user_id == current_user.id).first()
    opp = db.query(Opportunity).filter(Opportunity.id == opp_id, Opportunity.ngo_id == ngo.id).first()
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    db.delete(opp)
    db.commit()
    return {"ok": True}


@router.post("/{opp_id}/apply", response_model=ApplicationOut)
def apply_opportunity(opp_id: int, payload: ApplicationCreate, db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.volunteer))):
    opp = db.query(Opportunity).options(joinedload(Opportunity.ngo)).filter(Opportunity.id == opp_id, Opportunity.is_published == True).first()
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    v = db.query(VolunteerProfile).filter(VolunteerProfile.user_id == current_user.id).first()
    existing = db.query(Application).filter(Application.opportunity_id == opp_id, Application.volunteer_id == v.id).first()
    if existing:
        raise HTTPException(status_code=400, detail="You have already applied to this opportunity")
    # compute match
    v_skills = [vs.skill.name for vs in v.skills]
    v_interests = [vi.interest.name for vi in v.interests]
    v_days = [a.day_of_week for a in v.availability]
    volunteer_payload = {"skills": v_skills, "interests": v_interests, "availability_days": v_days, "availability_type": v.availability_type, "experience_level": v.experience_level, "city": current_user.city, "preferred_work_mode": v.preferred_work_mode}
    opp_payload = {"required_skills": [s.strip() for s in (opp.required_skills or "").split(",") if s.strip()], "preferred_skills": [s.strip() for s in (opp.preferred_skills or "").split(",") if s.strip()], "cause_category": opp.cause_category, "description": opp.description, "start_day": opp.start_date.strftime("%A") if opp.start_date else None, "end_day": opp.end_date.strftime("%A") if opp.end_date else None, "experience_required": opp.experience_required, "city": opp.city or opp.location, "work_mode": opp.work_mode}
    m = compute_match(volunteer_payload, opp_payload)
    app = Application(opportunity_id=opp_id, volunteer_id=v.id, message=payload.message, match_score=m["score"], match_explanation=m["explanation"])
    db.add(app)
    # notify NGO
    ngo_user_id = opp.ngo.user_id if opp.ngo else None
    if ngo_user_id:
        db.add(Notification(user_id=ngo_user_id, type="application_submitted", title="New application received", message=f"{current_user.full_name} applied for {opp.title} ({m['score']}% match).", link=f"/ngo/opportunities/{opp.id}"))
    db.commit()
    db.refresh(app)
    return ApplicationOut(
        id=app.id, opportunity_id=app.opportunity_id, volunteer_id=app.volunteer_id,
        volunteer_name=current_user.full_name, volunteer_email=current_user.email, volunteer_city=current_user.city,
        opportunity_title=opp.title, ngo_name=opp.ngo.organization_name if opp.ngo else None,
        message=app.message, status=app.status, match_score=app.match_score, match_explanation=app.match_explanation, created_at=app.created_at
    )


@router.post("/{opp_id}/save")
def toggle_save(opp_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.volunteer))):
    v = db.query(VolunteerProfile).filter(VolunteerProfile.user_id == current_user.id).first()
    opp = db.query(Opportunity).filter(Opportunity.id == opp_id).first()
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    existing = db.query(SavedOpportunity).filter(SavedOpportunity.volunteer_id == v.id, SavedOpportunity.opportunity_id == opp_id).first()
    if existing:
        db.delete(existing)
        db.commit()
        return {"saved": False}
    db.add(SavedOpportunity(volunteer_id=v.id, opportunity_id=opp_id))
    db.commit()
    return {"saved": True}
