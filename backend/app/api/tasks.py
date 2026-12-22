from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from app.database.session import get_db
from app.core.deps import get_current_user, require_roles
from app.models.models import User, UserRole, Task, NGOProfile, VolunteerProfile, Notification, TaskStatus

router = APIRouter(prefix="/tasks", tags=["tasks"])

def _serialize(t):
    return {"id":t.id,"opportunity_id":t.opportunity_id,"ngo_id":t.ngo_id,"volunteer_id":t.volunteer_id,"volunteer_name":t.volunteer.user.full_name if t.volunteer and t.volunteer.user else None,"ngo_name":t.ngo.organization_name if t.ngo else None,"opportunity_title":t.opportunity.title if t.opportunity else None,"title":t.title,"description":t.description,"priority":t.priority,"status":t.status.value,"due_date":t.due_date,"completion_notes":t.completion_notes,"created_at":t.created_at}

@router.get("")
def list_tasks(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    q = db.query(Task).options(joinedload(Task.volunteer).joinedload(VolunteerProfile.user), joinedload(Task.ngo), joinedload(Task.opportunity))
    if current_user.role == UserRole.volunteer:
        v = db.query(VolunteerProfile).filter(VolunteerProfile.user_id == current_user.id).first()
        q = q.filter(Task.volunteer_id == v.id)
    elif current_user.role == UserRole.ngo:
        ngo = db.query(NGOProfile).filter(NGOProfile.user_id == current_user.id).first()
        q = q.filter(Task.ngo_id == ngo.id)
    tasks = q.order_by(Task.created_at.desc()).all()
    today = date.today()
    changed = False
    for t in tasks:
        if t.due_date and t.due_date < today and t.status in (TaskStatus.pending, TaskStatus.in_progress):
            t.status = TaskStatus.overdue; changed = True
    if changed: db.commit()
    return [_serialize(t) for t in tasks]

@router.post("")
def create_task(payload: dict, db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.ngo))):
    ngo = db.query(NGOProfile).filter(NGOProfile.user_id == current_user.id).first()
    task = Task(ngo_id=ngo.id, opportunity_id=payload.get("opportunity_id"), volunteer_id=payload.get("volunteer_id"), title=payload["title"], description=payload.get("description"), priority=payload.get("priority","medium"), due_date=payload.get("due_date"))
    db.add(task); db.flush()
    if task.volunteer_id:
        v = db.query(VolunteerProfile).filter(VolunteerProfile.id == task.volunteer_id).first()
        if v: db.add(Notification(user_id=v.user_id, type="task_assigned", title="New task assigned", message=f"You were assigned a task: {task.title}", link="/volunteer/tasks"))
    db.commit(); db.refresh(task); return _serialize(task)

@router.put("/{task_id}")
def update_task(task_id: int, payload: dict, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    task = db.query(Task).options(joinedload(Task.volunteer).joinedload(VolunteerProfile.user), joinedload(Task.ngo), joinedload(Task.opportunity)).filter(Task.id == task_id).first()
    if not task: raise HTTPException(status_code=404, detail="Task not found")
    if current_user.role == UserRole.volunteer:
        v = db.query(VolunteerProfile).filter(VolunteerProfile.user_id == current_user.id).first()
        if task.volunteer_id != v.id: raise HTTPException(status_code=403, detail="Not your task")
        if "status" in payload: task.status = TaskStatus(payload["status"])
        if "completion_notes" in payload: task.completion_notes = payload["completion_notes"]
    elif current_user.role == UserRole.ngo:
        ngo = db.query(NGOProfile).filter(NGOProfile.user_id == current_user.id).first()
        if task.ngo_id != ngo.id: raise HTTPException(status_code=403, detail="Not your task")
        for f in ["title","description","priority","due_date","completion_notes","volunteer_id","opportunity_id"]:
            if f in payload: setattr(task, f, payload[f])
        if "status" in payload: task.status = TaskStatus(payload["status"])
    else:
        for f in ["title","description","priority","due_date","completion_notes","status"]:
            if f in payload: setattr(task, f, TaskStatus(payload[f]) if f=="status" else payload[f])
    db.commit(); db.refresh(task); return _serialize(task)

@router.delete("/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.ngo, UserRole.admin))):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task: raise HTTPException(status_code=404, detail="Task not found")
    if current_user.role == UserRole.ngo:
        ngo = db.query(NGOProfile).filter(NGOProfile.user_id == current_user.id).first()
        if task.ngo_id != ngo.id: raise HTTPException(status_code=403, detail="Not allowed")
    db.delete(task); db.commit(); return {"ok":True}
