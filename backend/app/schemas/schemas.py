from datetime import datetime, date, time
from typing import Optional, List, Any
from pydantic import BaseModel, EmailStr, Field
from app.models.models import UserRole, ApplicationStatus, TaskStatus


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    sub: str | None = None
    type: str | None = None


class UserBase(BaseModel):
    email: EmailStr
    full_name: str
    phone: Optional[str] = None
    city: Optional[str] = None
    role: UserRole
    avatar_url: Optional[str] = None


class UserCreate(UserBase):
    password: str = Field(min_length=6)
    # NGO fields
    organization_name: Optional[str] = None
    organization_description: Optional[str] = None
    organization_type: Optional[str] = None
    website: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    phone: Optional[str] = None
    city: Optional[str] = None
    role: UserRole
    avatar_url: Optional[str] = None
    is_active: bool
    is_verified: bool
    created_at: datetime

    class Config:
        from_attributes = True


class NGOProfileOut(BaseModel):
    id: int
    organization_name: str
    description: Optional[str] = None
    organization_type: Optional[str] = None
    website: Optional[str] = None
    verification_status: str

    class Config:
        from_attributes = True


class SkillOut(BaseModel):
    id: int
    name: str
    class Config:
        from_attributes = True


class InterestOut(BaseModel):
    id: int
    name: str
    class Config:
        from_attributes = True


class AvailabilitySlotIn(BaseModel):
    day_of_week: str
    start_time: Optional[time] = None
    end_time: Optional[time] = None


class AvailabilitySlotOut(AvailabilitySlotIn):
    id: int
    class Config:
        from_attributes = True


class VolunteerProfileIn(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    city: Optional[str] = None
    age: Optional[int] = None
    bio: Optional[str] = None
    experience_level: Optional[str] = None
    preferred_work_mode: Optional[str] = None
    preferred_distance_km: Optional[int] = None
    preferred_hours_per_week: Optional[int] = None
    availability_type: Optional[str] = None
    skills: List[str] = []
    interests: List[str] = []
    availability: List[AvailabilitySlotIn] = []


class VolunteerProfileOut(BaseModel):
    id: int
    user_id: int
    full_name: str
    email: EmailStr
    phone: Optional[str] = None
    city: Optional[str] = None
    age: Optional[int] = None
    bio: Optional[str] = None
    experience_level: Optional[str] = None
    preferred_work_mode: Optional[str] = None
    preferred_distance_km: Optional[int] = None
    preferred_hours_per_week: Optional[int] = None
    availability_type: Optional[str] = None
    total_hours: float = 0
    skills: List[str] = []
    interests: List[str] = []
    availability: List[AvailabilitySlotOut] = []
    profile_completion: int = 0

    class Config:
        from_attributes = True


class OpportunityBase(BaseModel):
    title: str
    description: str
    cause_category: str
    required_skills: List[str] = []
    preferred_skills: List[str] = []
    volunteers_required: int = 1
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    start_time: Optional[time] = None
    end_time: Optional[time] = None
    location: Optional[str] = None
    city: Optional[str] = None
    work_mode: str = "onsite"
    experience_required: Optional[str] = None
    responsibilities: Optional[str] = None
    application_deadline: Optional[date] = None
    duration_label: Optional[str] = None
    is_published: bool = True


class OpportunityCreate(OpportunityBase):
    pass


class OpportunityUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    cause_category: Optional[str] = None
    required_skills: Optional[List[str]] = None
    preferred_skills: Optional[List[str]] = None
    volunteers_required: Optional[int] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    start_time: Optional[time] = None
    end_time: Optional[time] = None
    location: Optional[str] = None
    city: Optional[str] = None
    work_mode: Optional[str] = None
    experience_required: Optional[str] = None
    responsibilities: Optional[str] = None
    application_deadline: Optional[date] = None
    duration_label: Optional[str] = None
    is_published: Optional[bool] = None


class OpportunityOut(OpportunityBase):
    id: int
    ngo_id: int
    ngo_name: Optional[str] = None
    created_at: datetime
    applications_count: int = 0
    accepted_count: int = 0
    match_score: Optional[float] = None
    match_explanation: Optional[str] = None
    match_breakdown: Optional[dict[str, Any]] = None
    is_saved: bool = False
    my_application_status: Optional[str] = None

    class Config:
        from_attributes = True


class ApplicationCreate(BaseModel):
    message: Optional[str] = None


class ApplicationOut(BaseModel):
    id: int
    opportunity_id: int
    volunteer_id: int
    volunteer_name: Optional[str] = None
    volunteer_email: Optional[str] = None
    volunteer_city: Optional[str] = None
    opportunity_title: Optional[str] = None
    ngo_name: Optional[str] = None
    message: Optional[str] = None
    status: ApplicationStatus
    match_score: Optional[float] = None
    match_explanation: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class TaskCreate(BaseModel):
    opportunity_id: Optional[int] = None
    volunteer_id: Optional[int] = None
    title: str
    description: Optional[str] = None
    priority: str = "medium"
    due_date: Optional[date] = None


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[TaskStatus] = None
    due_date: Optional[date] = None
    completion_notes: Optional[str] = None
    volunteer_id: Optional[int] = None


class TaskOut(BaseModel):
    id: int
    opportunity_id: Optional[int] = None
    ngo_id: int
    volunteer_id: Optional[int] = None
    volunteer_name: Optional[str] = None
    ngo_name: Optional[str] = None
    opportunity_title: Optional[str] = None
    title: str
    description: Optional[str] = None
    priority: str
    status: TaskStatus
    due_date: Optional[date] = None
    completion_notes: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class EventCreate(BaseModel):
    opportunity_id: int
    title: str
    description: Optional[str] = None
    event_date: date
    start_time: time
    end_time: time
    location: Optional[str] = None


class EventOut(BaseModel):
    id: int
    opportunity_id: int
    ngo_id: int
    title: str
    description: Optional[str] = None
    event_date: date
    start_time: time
    end_time: time
    location: Optional[str] = None
    ngo_name: Optional[str] = None
    opportunity_title: Optional[str] = None
    assigned_count: int = 0

    class Config:
        from_attributes = True


class NotificationOut(BaseModel):
    id: int
    type: str
    title: str
    message: str
    link: Optional[str] = None
    is_read: bool
    created_at: datetime

    class Config:
        from_attributes = True


class FeedbackCreate(BaseModel):
    to_user_id: int
    opportunity_id: int
    rating: int = Field(ge=1, le=5)
    comment: Optional[str] = None


class FeedbackOut(BaseModel):
    id: int
    from_user_id: int
    to_user_id: int
    opportunity_id: int
    rating: int
    comment: Optional[str] = None
    created_at: datetime
    from_name: Optional[str] = None
    to_name: Optional[str] = None
    opportunity_title: Optional[str] = None

    class Config:
        from_attributes = True


class ChatRequest(BaseModel):
    message: str
    context: Optional[dict[str, Any]] = None


class ChatResponse(BaseModel):
    reply: str
    provider: str
