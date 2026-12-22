from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from app.database.session import get_db
from app.core.deps import get_current_user, require_roles
from app.models.models import User, UserRole, Event, EventAssignment, NGOProfile, VolunteerProfile, Opportunity, Notification

router = APIRouter(prefix="/calendar", tags=["calendar"])

def _ser(e):
    return {"id":e.id,"opportunity_id":e.opportunity_id,"ngo_id":e.ngo_id,"title":e.title,"description":e.description,"event_date":e.event_date,"start_time":e.start_time,"end_time":e.end_time,"location":e.location,"opportunity_title":e.opportunity.title if e.opportunity else None,"assigned_count":len(e.assignments) if e.assignments else 0}

@router.get("/events")
def list_events(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    q = db.query(Event).options(joinedload(Event.opportunity), joinedload(Event.assignments))
    if current_user.role == UserRole.ngo:
        ngo = db.query(NGOProfile).filter(NGOProfile.user_id == current_user.id).first()
        q = q.filter(Event.ngo_id == ngo.id)
    elif current_user.role == UserRole.volunteer:
        v = db.query(VolunteerProfile).filter(VolunteerProfile.user_id == current_user.id).first()
        ids = [a.event_id for a in db.query(EventAssignment).filter(EventAssignment.volunteer_id == v.id).all()]
        if not ids: return []
        q = q.filter(Event.id.in_(ids))
    return [_ser(e) for e in q.order_by(Event.event_date.asc(), Event.start_time.asc()).all()]

@router.post("/events")
def create_event(payload: dict, db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.ngo))):
    ngo = db.query(NGOProfile).filter(NGOProfile.user_id == current_user.id).first()
    opp = db.query(Opportunity).filter(Opportunity.id == payload["opportunity_id"], Opportunity.ngo_id == ngo.id).first()
    if not opp: raise HTTPException(status_code=404, detail="Opportunity not found for this NGO")
    event = Event(opportunity_id=opp.id, ngo_id=ngo.id, title=payload["title"], description=payload.get("description"), event_date=payload["event_date"], start_time=payload["start_time"], end_time=payload["end_time"], location=payload.get("location") or opp.location)
    db.add(event); db.commit(); db.refresh(event); return _ser(event)

@router.post("/events/{event_id}/assign")
def assign_volunteer(event_id: int, payload: dict, db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.ngo))):
    ngo = db.query(NGOProfile).filter(NGOProfile.user_id == current_user.id).first()
    event = db.query(Event).filter(Event.id == event_id, Event.ngo_id == ngo.id).first()
    if not event: raise HTTPException(status_code=404, detail="Event not found")
    volunteer_id = payload.get("volunteer_id")
    v = db.query(VolunteerProfile).filter(VolunteerProfile.id == volunteer_id).first()
    if not v: raise HTTPException(status_code=404, detail="Volunteer not found")
    if db.query(EventAssignment).filter(EventAssignment.event_id==event_id, EventAssignment.volunteer_id==volunteer_id).first():
        raise HTTPException(status_code=400, detail="Volunteer already assigned to this event")
    for oa in db.query(EventAssignment).options(joinedload(EventAssignment.event)).filter(EventAssignment.volunteer_id==volunteer_id).all():
        ev = oa.event
        if ev.event_date == event.event_date and not (event.end_time <= ev.start_time or event.start_time >= ev.end_time):
            raise HTTPException(status_code=400, detail=f"Schedule conflict with '{ev.title}' on {ev.event_date}")
    db.add(EventAssignment(event_id=event_id, volunteer_id=volunteer_id))
    db.add(Notification(user_id=v.user_id, type="event_assigned", title="Event assignment", message=f"You were assigned to '{event.title}' on {event.event_date}.", link="/volunteer/calendar"))
    db.commit(); return {"ok":True}
