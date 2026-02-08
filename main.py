from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from database import engine, get_db, Base
from models import User, Event, Department, Role
from schemas import (
    UserCreate, UserRead, UserWithEvents,
    EventCreate, EventRead, EventWithParticipants, EventResponse,
    RoleCreate, RoleRead,
    DepartmentCreate, DepartmentRead, DepartmentWithEvents
)
from repository import (
    UserRepository, EventRepository, DepartmentRepository, RoleRepository
)
from service import UserService, EventService, RoleService, DepartmentService

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Space Station Event Manager",
    description="A system for managing events on a space station",
    version="1.0.0"
)


def init_db():
    """Initialize database with default data"""
    db = next(get_db())
    try:
        RoleService.initialize_default_roles(db)
        DepartmentService.initialize_default_departments(db)
    finally:
        db.close()


@app.on_event("startup")
async def startup_event():
    """Initialize default roles and departments on startup"""
    init_db()

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Space Station Event Manager API",
        "version": "1.0.0",
        "documentation": "/docs"
    }

@app.post("/roles", response_model=RoleRead, tags=["Roles"])
async def create_role(role: RoleCreate, db: Session = Depends(get_db)):
    """Create a new role"""
    try:
        db_role = RoleRepository.create_role(db, role)
        return db_role
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/roles/{role_id}", response_model=RoleRead, tags=["Roles"])
async def get_role(role_id: int, db: Session = Depends(get_db)):
    """Get a role by ID"""
    role = RoleRepository.get_role_by_id(db, role_id)
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    return role

@app.post("/departments", response_model=DepartmentRead, tags=["Departments"])
async def create_department(department: DepartmentCreate, db: Session = Depends(get_db)):
    """Create a new department"""
    try:
        db_department = DepartmentRepository.create_department(db, department)
        return db_department
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/departments/{department_id}", response_model=DepartmentWithEvents, tags=["Departments"])
async def get_department(department_id: int, db: Session = Depends(get_db)):
    """Get a department by ID with all its events"""
    department = DepartmentRepository.get_department_by_id(db, department_id)
    if not department:
        raise HTTPException(status_code=404, detail="Department not found")
    return department


@app.get("/departments", response_model=List[DepartmentRead], tags=["Departments"])
async def get_all_departments(db: Session = Depends(get_db)):
    """Get all departments"""
    return DepartmentRepository.get_all_departments(db)
@app.post("/users", response_model=UserRead, tags=["Users"])
async def create_user(user: UserCreate, db: Session = Depends(get_db)):
    """Create a new user (astronaut)"""
    try:
        db_user = UserRepository.create_user(db, user)
        return db_user
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/users/{user_id}", response_model=UserWithEvents, tags=["Users"])
async def get_user(user_id: int, db: Session = Depends(get_db)):
    """Get a user by ID with all their events"""
    user = UserRepository.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user



@app.get("/users", response_model=List[UserRead], tags=["Users"])
async def get_all_users(db: Session = Depends(get_db)):
    """Get all users"""
    return UserRepository.get_all_users(db)


@app.post("/events", response_model=dict, tags=["Events"])
async def create_event(event: EventCreate, db: Session = Depends(get_db)):
    """Create a new event"""
    try:
        result = EventService.create_event(db, event)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/events/{event_id}", response_model=EventWithParticipants, tags=["Events"])
async def get_event(event_id: int, db: Session = Depends(get_db)):
    """Get an event by ID with all its participants"""
    event = EventRepository.get_event_by_id(db, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    return {
        **event.__dict__,
        "participant_count": len(event.participants),
        "department": event.department
    }


@app.get("/events", response_model=List[EventResponse], tags=["Events"])
async def get_all_events(db: Session = Depends(get_db)):
    """Get all events sorted by priority and date"""
    try:
        events = EventService.get_all_events_sorted(db)
        return [
            {
                **event.__dict__,
                "participant_count": len(event.participants),
                "department": event.department
            }
            for event in events
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/departments/{department_id}/events", response_model=List[EventResponse], tags=["Events"])
async def get_department_events(department_id: int, db: Session = Depends(get_db)):
    """Get all events for a specific department, sorted by priority and date"""
    try:
        events = EventService.get_department_events(db, department_id)
        return [
            {
                **event.__dict__,
                "participant_count": len(event.participants),
                "department": event.department
            }
            for event in events
        ]
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/users/{user_id}/events", response_model=List[EventResponse], tags=["Events"])
async def get_user_events(user_id: int, db: Session = Depends(get_db)):
    """Get all events for a specific user, sorted by priority and date"""
    try:
        events = EventService.get_user_events(db, user_id)
        return [
            {
                **event.__dict__,
                "participant_count": len(event.participants),
                "department": event.department
            }
            for event in events
        ]
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/users/{user_id}/recommended-events", response_model=List[EventResponse], tags=["Events"])
async def get_recommended_events(user_id: int, db: Session = Depends(get_db)):
    """Get all recommended events for a user (Medical events for Scientists)"""
    try:
        events = EventService.get_recommended_events(db, user_id)
        return [
            {
                **event.__dict__,
                "participant_count": len(event.participants),
                "department": event.department
            }
            for event in events
        ]
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
@app.post("/events/{event_id}/participants/{user_id}", response_model=dict, tags=["Event Participants"])
async def add_participant_to_event(event_id: int, user_id: int, db: Session = Depends(get_db)):
    """Add a user to an event as a participant"""
    try:
        result = EventService.add_participant_to_event(db, event_id, user_id)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/events/{event_id}/participants/{user_id}", response_model=dict, tags=["Event Participants"])
async def remove_participant_from_event(event_id: int, user_id: int, db: Session = Depends(get_db)):
    """Remove a user from event participants"""
    try:
        event = EventRepository.get_event_by_id(db, event_id)
        user = EventRepository.get_user_by_id(db, user_id)
        
        if not event:
            raise ValueError("Event not found")
        if not user:
            raise ValueError("User not found")
        
        updated_event = EventRepository.remove_participant_from_event(db, event_id, user_id)
        EventRepository.update_event_priority(db, event_id)
        
        return {
            "success": True,
            "event_id": event_id,
            "user_id": user_id,
            "message": f"User '{user.name}' removed from event '{event.name}'",
            "participant_count": len(updated_event.participants)
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
