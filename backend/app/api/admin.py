from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.core.deps import require_roles
from app.models.models import User, UserRole, NGOProfile, VolunteerProfile, Opportunity, Application

router = APIRouter(prefix="/admin", tags=["admin"])

@router.get("/overview")
def overview(db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.admin))):
    from app.models.models import ApplicationStatus
    return {"total_users":db.query(User).count(),"total_volunteers":db.query(User).filter(User.role==UserRole.volunteer).count(),"total_ngos":db.query(User).filter(User.role==UserRole.ngo).count(),"total_opportunities":db.query(Opportunity).count(),"total_applications":db.query(Application).count(),"pending_ngo_verifications":db.query(NGOProfile).filter(NGOProfile.verification_status=="pending").count()}

@router.get("/users")
def list_users(db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.admin))):
    users = db.query(User).order_by(User.created_at.desc()).all()
    out=[]
    for u in users:
        org=None; verification=None
        if u.role==UserRole.ngo and u.ngo_profile:
            org=u.ngo_profile.organization_name; verification=u.ngo_profile.verification_status
        out.append({"id":u.id,"full_name":u.full_name,"email":u.email,"role":u.role.value,"city":u.city,"is_active":u.is_active,"is_verified":u.is_verified,"organization_name":org,"verification_status":verification,"created_at":u.created_at})
    return out

@router.post("/users/{user_id}/toggle-active")
def toggle_active(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.admin))):
    user = db.query(User).filter(User.id==user_id).first()
    if not user: raise HTTPException(status_code=404, detail="User not found")
    if user.role == UserRole.admin: raise HTTPException(status_code=400, detail="Cannot deactivate admin")
    user.is_active = not user.is_active; db.commit(); return {"ok":True, "is_active":user.is_active}

@router.post("/ngos/{user_id}/verify")
def verify_ngo(user_id: int, payload: dict, db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.admin))):
    ngo = db.query(NGOProfile).filter(NGOProfile.user_id==user_id).first()
    if not ngo: raise HTTPException(status_code=404, detail="NGO not found")
    status = payload.get("status","verified")
    if status not in ("verified","rejected","pending"): raise HTTPException(status_code=400, detail="Invalid status")
    ngo.verification_status = status; ngo.user.is_verified = (status=="verified")
    db.commit(); return {"ok":True, "verification_status":status}

@router.get("/opportunities")
def list_opportunities(db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.admin))):
    opps = db.query(Opportunity).order_by(Opportunity.created_at.desc()).all()
    return [{"id":o.id,"title":o.title,"ngo_name":o.ngo.organization_name if o.ngo else None,"cause_category":o.cause_category,"city":o.city or o.location,"is_published":o.is_published,"applications_count":len(o.applications),"created_at":o.created_at} for o in opps]
