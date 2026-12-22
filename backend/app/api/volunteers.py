from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from app.database.session import get_db
from app.core.deps import require_roles
from app.models.models import User, UserRole, VolunteerProfile, Skill, VolunteerSkill, Interest, VolunteerInterest, AvailabilitySlot, Application, ApplicationStatus, Task, ParticipationRecord, VolunteerAchievement, Achievement
from app.schemas.schemas import VolunteerProfileIn, VolunteerProfileOut, AvailabilitySlotOut

router = APIRouter(prefix="/volunteers", tags=["volunteers"])


def _get_or_create_skill(db: Session, name: str) -> Skill:
    name_clean = name.strip()
    skill = db.query(Skill).filter(Skill.name.ilike(name_clean)).first()
    if not skill:
        skill = Skill(name=name_clean)
        db.add(skill)
        db.flush()
    return skill


def _get_or_create_interest(db: Session, name: str) -> Interest:
    name_clean = name.strip()
    interest = db.query(Interest).filter(Interest.name.ilike(name_clean)).first()
    if not interest:
        interest = Interest(name=name_clean)
        db.add(interest)
        db.flush()
    return interest


def _profile_completion(user: User, profile: VolunteerProfile) -> int:
    checks = [
        bool(user.full_name),
        bool(user.city),
        bool(profile.bio),
        bool(profile.experience_level),
        len(profile.skills) > 0,
        len(profile.interests) > 0,
        len(profile.availability) > 0,
        bool(profile.preferred_work_mode),
    ]
    return round(sum(1 for c in checks if c) / len(checks) * 100)


def _serialize_profile(user: User, profile: VolunteerProfile) -> VolunteerProfileOut:
    return VolunteerProfileOut(
        id=profile.id,
        user_id=user.id,
        full_name=user.full_name,
        email=user.email,
        phone=user.phone,
        city=user.city,
        age=profile.age,
        bio=profile.bio,
        experience_level=profile.experience_level,
        preferred_work_mode=profile.preferred_work_mode,
        preferred_distance_km=profile.preferred_distance_km,
        preferred_hours_per_week=profile.preferred_hours_per_week,
        availability_type=profile.availability_type,
        total_hours=profile.total_hours or 0,
        skills=[vs.skill.name for vs in profile.skills],
        interests=[vi.interest.name for vi in profile.interests],
        availability=[AvailabilitySlotOut(id=a.id, day_of_week=a.day_of_week, start_time=a.start_time, end_time=a.end_time) for a in profile.availability],
        profile_completion=_profile_completion(user, profile),
    )


@router.get("/me/profile", response_model=VolunteerProfileOut)
def get_my_profile(db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.volunteer))):
    profile = db.query(VolunteerProfile).options(
        joinedload(VolunteerProfile.skills).joinedload(VolunteerSkill.skill),
        joinedload(VolunteerProfile.interests).joinedload(VolunteerInterest.interest),
        joinedload(VolunteerProfile.availability),
    ).filter(VolunteerProfile.user_id == current_user.id).first()
    if not profile:
        profile = VolunteerProfile(user_id=current_user.id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return _serialize_profile(current_user, profile)


@router.put("/me/profile", response_model=VolunteerProfileOut)
def update_my_profile(payload: VolunteerProfileIn, db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.volunteer))):
    profile = db.query(VolunteerProfile).options(
        joinedload(VolunteerProfile.skills).joinedload(VolunteerSkill.skill),
        joinedload(VolunteerProfile.interests).joinedload(VolunteerInterest.interest),
        joinedload(VolunteerProfile.availability),
    ).filter(VolunteerProfile.user_id == current_user.id).first()
    if not profile:
        profile = VolunteerProfile(user_id=current_user.id)
        db.add(profile)
        db.flush()

    # update user fields
    if payload.full_name is not None: current_user.full_name = payload.full_name
    if payload.phone is not None: current_user.phone = payload.phone
    if payload.city is not None: current_user.city = payload.city

    # profile fields
    for field in ["age", "bio", "experience_level", "preferred_work_mode", "preferred_distance_km", "preferred_hours_per_week", "availability_type"]:
        val = getattr(payload, field)
        if val is not None:
            setattr(profile, field, val)

    # skills
    if payload.skills is not None:
        profile.skills.clear()
        db.flush()
        seen = set()
        for s in payload.skills:
            s_clean = s.strip()
            if not s_clean: continue
            key = s_clean.lower()
            if key in seen: continue
            seen.add(key)
            skill = _get_or_create_skill(db, s_clean)
            profile.skills.append(VolunteerSkill(skill_id=skill.id))

    # interests
    if payload.interests is not None:
        profile.interests.clear()
        db.flush()
        seen = set()
        for i in payload.interests:
            i_clean = i.strip()
            if not i_clean: continue
            key = i_clean.lower()
            if key in seen: continue
            seen.add(key)
            interest = _get_or_create_interest(db, i_clean)
            profile.interests.append(VolunteerInterest(interest_id=interest.id))

    # availability
    if payload.availability is not None:
        profile.availability.clear()
        db.flush()
        for slot in payload.availability:
            if not slot.day_of_week: continue
            profile.availability.append(AvailabilitySlot(day_of_week=slot.day_of_week, start_time=slot.start_time, end_time=slot.end_time))

    db.commit()
    db.refresh(profile)
    return _serialize_profile(current_user, profile)


@router.get("/me/dashboard")
def volunteer_dashboard(db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.volunteer))):
    profile = db.query(VolunteerProfile).filter(VolunteerProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    apps = db.query(Application).filter(Application.volunteer_id == profile.id).all()
    pending = sum(1 for a in apps if a.status.value == "pending")
    accepted = sum(1 for a in apps if a.status.value == "accepted")
    completed = db.query(ParticipationRecord).filter(ParticipationRecord.volunteer_id == profile.id).count()
    tasks = db.query(Task).filter(Task.volunteer_id == profile.id).all()
    active_tasks = sum(1 for t in tasks if t.status.value in ("pending", "in_progress"))
    # achievements
    earned = db.query(VolunteerAchievement).filter(VolunteerAchievement.volunteer_id == profile.id).count()
    return {
        "welcome_name": current_user.full_name.split(" ")[0],
        "profile_completion": _profile_completion(current_user, profile),
        "pending_applications": pending,
        "accepted_applications": accepted,
        "completed_activities": completed,
        "active_tasks": active_tasks,
        "total_hours": profile.total_hours or 0,
        "badges_earned": earned,
    }


@router.get("/me/achievements")
def my_achievements(db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.volunteer))):
    profile = db.query(VolunteerProfile).filter(VolunteerProfile.user_id == current_user.id).first()
    if not profile:
        return []
    rows = db.query(VolunteerAchievement).options(joinedload(VolunteerAchievement.achievement)).filter(VolunteerAchievement.volunteer_id == profile.id).all()
    return [
        {"id": r.achievement.id, "code": r.achievement.code, "name": r.achievement.name, "description": r.achievement.description, "icon": r.achievement.icon, "awarded_at": r.awarded_at}
        for r in rows
    ]


@router.get("/me/applications")
def my_applications(db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.volunteer))):
    profile = db.query(VolunteerProfile).filter(VolunteerProfile.user_id == current_user.id).first()
    if not profile:
        return []
    apps = db.query(Application).options(joinedload(Application.opportunity)).filter(Application.volunteer_id == profile.id).order_by(Application.created_at.desc()).all()
    out = []
    for a in apps:
        opp = a.opportunity
        ngo_name = None
        if opp and opp.ngo and opp.ngo.organization_name:
            ngo_name = opp.ngo.organization_name
        out.append({
            "id": a.id,
            "opportunity_id": a.opportunity_id,
            "opportunity_title": opp.title if opp else None,
            "ngo_name": ngo_name,
            "status": a.status.value,
            "match_score": a.match_score,
            "message": a.message,
            "created_at": a.created_at,
        })
    return out

@router.post("/me/applications/{app_id}/withdraw")
def withdraw_application(app_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.volunteer))):
    profile = db.query(VolunteerProfile).filter(VolunteerProfile.user_id == current_user.id).first()
    app = db.query(Application).filter(Application.id == app_id, Application.volunteer_id == profile.id).first()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    if app.status.value != "pending":
        raise HTTPException(status_code=400, detail="Only pending applications can be withdrawn")
    app.status = ApplicationStatus.withdrawn
    db.commit()
    return {"ok": True}

@router.get("/me/history")
def my_history(db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.volunteer))):
    profile = db.query(VolunteerProfile).filter(VolunteerProfile.user_id == current_user.id).first()
    if not profile:
        return []
    rows = db.query(ParticipationRecord).options(joinedload(ParticipationRecord.opportunity), joinedload(ParticipationRecord.ngo)).filter(ParticipationRecord.volunteer_id == profile.id).order_by(ParticipationRecord.date.desc()).all()
    return [{"id":r.id,"opportunity_title":r.opportunity.title if r.opportunity else None,"ngo_name":r.ngo.organization_name if r.ngo else None,"hours":r.hours,"date":r.date,"status":r.status,"notes":r.notes} for r in rows]

