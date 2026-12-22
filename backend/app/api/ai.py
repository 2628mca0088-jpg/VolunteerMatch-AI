from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.core.deps import get_current_user
from app.models.models import User, VolunteerProfile, NGOProfile
from app.schemas.schemas import ChatRequest, ChatResponse
from app.services.ai.service import ai_service

router = APIRouter(prefix="/ai", tags=["ai"])

@router.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    context = {"role": current_user.role.value, "name": current_user.full_name, "city": current_user.city}
    if current_user.role.value == "volunteer":
        v = db.query(VolunteerProfile).filter(VolunteerProfile.user_id == current_user.id).first()
        if v:
            context["skills"] = [vs.skill.name for vs in v.skills]
            context["interests"] = [vi.interest.name for vi in v.interests]
            context["experience_level"] = v.experience_level
    elif current_user.role.value == "ngo":
        ngo = db.query(NGOProfile).filter(NGOProfile.user_id == current_user.id).first()
        if ngo: context["organization_name"] = ngo.organization_name
    if payload.context:
        for k in ["page","opportunity_title","cause_category"]:
            if k in payload.context: context[k] = payload.context[k]
    result = ai_service.chat(payload.message, context)
    return ChatResponse(**result)

@router.post("/generate-description")
def generate_description(payload: dict, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    text = ai_service.generate_opportunity_description(payload or {})
    return {"description": text, "provider": ai_service.provider}
