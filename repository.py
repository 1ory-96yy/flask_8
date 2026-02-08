from sqlalchemy.orm import Session
from sqlalchemy import desc
from datetime import datetime
from typing import List, Optional
from models import User, Event, Department, Role, user_event_association, recommended_events_table
from schemas import UserCreate, EventCreate, RoleCreate, DepartmentCreate


class RoleRepository:
    """Repository for Role operations"""
    
    @staticmethod
    def create_role(db: Session, role: RoleCreate) -> Role:
        """Create a new role"""
        db_role = Role(name=role.name, description=role.description)
        db.add(db_role)
        db.commit()
        db.refresh(db_role)
        return db_role
    
    @staticmethod
    def get_role_by_name(db: Session, name: str) -> Optional[Role]:
        """Get role by name"""
        return db.query(Role).filter(Role.name == name).first()
    
    @staticmethod
    def get_role_by_id(db: Session, role_id: int) -> Optional[Role]:
        """Get role by id"""
        return db.query(Role).filter(Role.id == role_id).first()


class DepartmentRepository:
    """Repository for Department operations"""
    
    @staticmethod
    def create_department(db: Session, department: DepartmentCreate) -> Department:
        """Create a new department"""
        db_department = Department(name=department.name, description=department.description)
        db.add(db_department)
        db.commit()
        db.refresh(db_department)
        return db_department
    
    @staticmethod
    def get_department_by_id(db: Session, department_id: int) -> Optional[Department]:
        """Get department by id"""
        return db.query(Department).filter(Department.id == department_id).first()
    
    @staticmethod
    def get_all_departments(db: Session) -> List[Department]:
        """Get all departments"""
        return db.query(Department).all()


class UserRepository:
    """Repository for User operations"""
    
    @staticmethod
    def create_user(db: Session, user: UserCreate) -> User:
        """Create a new user"""
        db_user = User(name=user.name, email=user.email, role_id=user.role_id)
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user
    
    @staticmethod
    def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
        """Get user by id"""
        return db.query(User).filter(User.id == user_id).first()
    
    @staticmethod
    def get_user_by_email(db: Session, email: str) -> Optional[User]:
        """Get user by email"""
        return db.query(User).filter(User.email == email).first()
    
    @staticmethod
    def get_all_users(db: Session) -> List[User]:
        """Get all users"""
        return db.query(User).all()
    
    @staticmethod
    def get_user_by_email(db: Session, email: str) -> Optional[User]:
        """Get user by email"""
        return db.query(User).filter(User.email == email).first()


class EventRepository:
    """Repository for Event operations"""
    
    @staticmethod
    def create_event(db: Session, event: EventCreate) -> Event:
        """Create a new event"""
        db_event = Event(
            name=event.name,
            description=event.description,
            date=event.date,
            department_id=event.department_id,
            priority="Low" 
        )
        db.add(db_event)
        db.commit()
        db.refresh(db_event)
        return db_event
    
    @staticmethod
    def get_event_by_id(db: Session, event_id: int) -> Optional[Event]:
        """Get event by id"""
        return db.query(Event).filter(Event.id == event_id).first()
    
    @staticmethod
    def get_events_by_department(db: Session, department_id: int) -> List[Event]:
        """Get all events for a specific department"""
        return db.query(Event).filter(Event.department_id == department_id).all()
    
    @staticmethod
    def get_events_by_user(db: Session, user_id: int) -> List[Event]:
        """Get all events for a specific user"""
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return []
        return user.events
    
    @staticmethod
    def get_all_events(db: Session) -> List[Event]:
        """Get all events"""
        return db.query(Event).all()
    
    @staticmethod
    def add_participant_to_event(db: Session, event_id: int, user_id: int) -> Event:
        """Add a user as a participant to an event"""
        db_event = db.query(Event).filter(Event.id == event_id).first()
        db_user = db.query(User).filter(User.id == user_id).first()
        
        if db_event and db_user:
            if db_user not in db_event.participants:
                db_event.participants.append(db_user)
                db.commit()
                db.refresh(db_event)
        
        return db_event
    
    @staticmethod
    def remove_participant_from_event(db: Session, event_id: int, user_id: int) -> Event:
        """Remove a user from event participants"""
        db_event = db.query(Event).filter(Event.id == event_id).first()
        db_user = db.query(User).filter(User.id == user_id).first()
        
        if db_event and db_user:
            if db_user in db_event.participants:
                db_event.participants.remove(db_user)
                db.commit()
                db.refresh(db_event)
        
        return db_event
    
    @staticmethod
    def update_event_priority(db: Session, event_id: int) -> Optional[Event]:
        """Update event priority based on participant count"""
        db_event = db.query(Event).filter(Event.id == event_id).first()
        
        if db_event:
            participant_count = len(db_event.participants)
            
            if participant_count > 3:
                db_event.priority = "High"
            elif participant_count >= 2:
                db_event.priority = "Medium"
            else:
                db_event.priority = "Low"
            
            db.commit()
            db.refresh(db_event)
        
        return db_event
    
    @staticmethod
    def get_events_sorted_by_priority_and_date(db: Session) -> List[Event]:
        """Get all events sorted by priority (High -> Medium -> Low) and then by date"""
        all_events = db.query(Event).all()
        priority_order = {"High": 0, "Medium": 1, "Low": 2}
        
        sorted_events = sorted(
            all_events,
            key=lambda e: (priority_order.get(e.priority, 3), e.date)
        )
        
        return sorted_events
    
    @staticmethod
    def add_recommended_event(db: Session, user_id: int, event_id: int) -> None:
        """Add an event to user's recommended events"""
        user = db.query(User).filter(User.id == user_id).first()
        event = db.query(Event).filter(Event.id == event_id).first()
        
        if user and event:
            if event not in user.recommended_events:
                user.recommended_events.append(event)
                db.commit()
    
    @staticmethod
    def get_recommended_events_for_user(db: Session, user_id: int) -> List[Event]:
        """Get all recommended events for a user"""
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return []
        return user.recommended_events
