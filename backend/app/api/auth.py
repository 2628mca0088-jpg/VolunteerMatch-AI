from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.schemas.schemas import UserCreate, UserLogin, UserOut, Token
from app.models.models import User, UserRole, VolunteerProfile, NGOProfile
from app.core.security import get_password_hash, verify_password, create_access_token, create_refresh_token, decode_token
from app.core.deps import get_current_user

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserOut)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email.lower()).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    if payload.role not in (UserRole.volunteer, UserRole.ngo):
        raise HTTPException(status_code=400, detail="Role must be volunteer or ngo")
    if payload.role == UserRole.ngo and not payload.organization_name:
        raise HTTPException(status_code=400, detail="Organization name is required for NGO registration")

    user = User(
        email=payload.email.lower(),
        hashed_password=get_password_hash(payload.password),
        full_name=payload.full_name,
        phone=payload.phone,
        city=payload.city,
        role=payload.role,
        is_verified=(payload.role == UserRole.volunteer),
    )
    db.add(user)
    db.flush()

    if payload.role == UserRole.volunteer:
        db.add(VolunteerProfile(user_id=user.id))
    else:
        db.add(NGOProfile(
            user_id=user.id,
            organization_name=payload.organization_name or payload.full_name,
            description=payload.organization_description,
            organization_type=payload.organization_type,
            website=payload.website,
            verification_status="pending",
        ))
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=Token)
def login(payload: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is inactive")
    return Token(
        access_token=create_access_token(str(user.id)),
        refresh_token=create_refresh_token(str(user.id)),
    )


@router.post("/refresh", response_model=Token)
def refresh(token: str, db: Session = Depends(get_db)):
    payload = decode_token(token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    user = db.query(User).filter(User.id == int(payload["sub"])).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return Token(
        access_token=create_access_token(str(user.id)),
        refresh_token=create_refresh_token(str(user.id)),
    )


@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)):
    return current_user


@router.post("/logout")
def logout():
    # JWT stateless logout handled client-side; endpoint exists for API completeness.
    return {"ok": True}
