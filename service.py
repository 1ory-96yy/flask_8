from sqlalchemy.orm import Session
from datetime import datetime
from typing import List, Optional
from models import User, Event, Department, Role, RoleEnum
from schemas import EventCreate
from repository import (
    UserRepository, EventRepository, DepartmentRepository, 
    RoleRepository
)


class EventService:
    """Service layer for Event business logic"""
    
    MAX_PARTICIPANTS = 5
    
    @staticmethod
    def create_event(db: Session, event: EventCreate) -> dict:
        """Create event with business logic validation"""
        creator_role = RoleRepository.get_role_by_id(db, event.created_by_role_id)
        if not creator_role:
            raise ValueError("Creator role not found")
        
        if creator_role.name != RoleEnum.COMMANDER.value:
            pass
        

        department = DepartmentRepository.get_department_by_id(db, event.department_id)
        if not department:
            raise ValueError("Department not found")
        
        new_event = EventRepository.create_event(db, event)
        
        if department.name.lower() == "medical":
            scientists = db.query(User).join(User.role).filter(Role.name == RoleEnum.SCIENTIST.value).all()
            for scientist in scientists:
                EventRepository.add_recommended_event(db, scientist.id, new_event.id)
        
        return {
            "success": True,
            "event_id": new_event.id,
            "message": f"Event '{new_event.name}' created successfully"
        }
    
    @staticmethod
    def add_participant_to_event(db: Session, event_id: int, user_id: int) -> dict:
        """Add participant to event with business logic validation"""
        
        event = EventRepository.get_event_by_id(db, event_id)
        user = UserRepository.get_user_by_id(db, user_id)
        
        if not event:
            raise ValueError("Event not found")
        if not user:
            raise ValueError("User not found")
        
        if len(event.participants) >= EventService.MAX_PARTICIPANTS:
            raise ValueError(f"Event has reached maximum participants limit ({EventService.MAX_PARTICIPANTS})")
        
        user_events = EventRepository.get_events_by_user(db, user_id)
        for existing_event in user_events:
            if EventService._events_overlap(existing_event, event):
                raise ValueError(
                    f"User already has an event at the same time: '{existing_event.name}' "
                    f"on {existing_event.date}"
                )
        
        updated_event = EventRepository.add_participant_to_event(db, event_id, user_id)
        
        EventRepository.update_event_priority(db, event_id)
        
        return {
            "success": True,
            "event_id": event_id,
            "user_id": user_id,
            "message": f"User '{user.name}' added to event '{event.name}'",
            "participant_count": len(updated_event.participants)
        }
    
    @staticmethod
    def _events_overlap(event1: Event, event2: Event) -> bool:
        """Check if two events happen at the same time"""
        return event1.date == event2.date
    
    @staticmethod
    def get_user_events(db: Session, user_id: int) -> List[Event]:
        """Get all events for a user"""
        user = UserRepository.get_user_by_id(db, user_id)
        if not user:
            raise ValueError("User not found")
        
        events = EventRepository.get_events_by_user(db, user_id)
        priority_order = {"High": 0, "Medium": 1, "Low": 2}
        
        sorted_events = sorted(
            events,
            key=lambda e: (priority_order.get(e.priority, 3), e.date)
        )
        
        return sorted_events
    
    @staticmethod
    def get_department_events(db: Session, department_id: int) -> List[Event]:
        """Get all events for a department"""
        department = DepartmentRepository.get_department_by_id(db, department_id)
        if not department:
            raise ValueError("Department not found")
        
        events = EventRepository.get_events_by_department(db, department_id)
        priority_order = {"High": 0, "Medium": 1, "Low": 2}
        
        sorted_events = sorted(
            events,
            key=lambda e: (priority_order.get(e.priority, 3), e.date)
        )
        
        return sorted_events
    
    @staticmethod
    def get_all_events_sorted(db: Session) -> List[Event]:
        """Get all events sorted by priority and date"""
        return EventRepository.get_events_sorted_by_priority_and_date(db)
    
    @staticmethod
    def get_recommended_events(db: Session, user_id: int) -> List[Event]:
        """Get recommended events for a user (for Scientists with Medical events)"""
        user = UserRepository.get_user_by_id(db, user_id)
        if not user:
            raise ValueError("User not found")
        
        events = EventRepository.get_recommended_events_for_user(db, user_id)
        priority_order = {"High": 0, "Medium": 1, "Low": 2}
        
        sorted_events = sorted(
            events,
            key=lambda e: (priority_order.get(e.priority, 3), e.date)
        )
        
        return sorted_events


class UserService:
    """Service layer for User operations"""
    
    @staticmethod
    def create_user(db: Session, name: str, email: str, role_id: int) -> User:
        """Create a new user"""
        role = RoleRepository.get_role_by_id(db, role_id)
        if not role:
            raise ValueError("Role not found")
        
        existing_user = UserRepository.get_user_by_email(db, email)
        if existing_user:
            raise ValueError("Email already registered")
        
        from schemas import UserCreate
        user_data = UserCreate(name=name, email=email, role_id=role_id)
        return UserRepository.create_user(db, user_data)


class RoleService:
    """Service layer for Role operations"""
    
    @staticmethod
    def initialize_default_roles(db: Session) -> None:
        """Initialize default roles if they don't exist"""
        default_roles = [
            {"name": RoleEnum.CREW.value, "description": "Regular crew member"},
            {"name": RoleEnum.COMMANDER.value, "description": "Commander with special privileges"},
            {"name": RoleEnum.SCIENTIST.value, "description": "Scientist who conducts research"}
        ]
        
        for role_data in default_roles:
            existing_role = RoleRepository.get_role_by_name(db, role_data["name"])
            if not existing_role:
                from schemas import RoleCreate
                role = RoleCreate(name=role_data["name"], description=role_data["description"])
                RoleRepository.create_role(db, role)


class DepartmentService:
    """Service layer for Department operations"""
    
    @staticmethod
    def initialize_default_departments(db: Session) -> None:
        """Initialize default departments if they don't exist"""
        default_departments = [
            {"name": "Scientific", "description": "Scientific research department"},
            {"name": "Technical", "description": "Technical maintenance department"},
            {"name": "Medical", "description": "Medical services department"}
        ]
        
        for dept_data in default_departments:
            existing_dept = db.query(Department).filter(Department.name == dept_data["name"]).first()
            if not existing_dept:
                from schemas import DepartmentCreate
                dept = DepartmentCreate(name=dept_data["name"], description=dept_data["description"])
                DepartmentRepository.create_department(db, dept)
