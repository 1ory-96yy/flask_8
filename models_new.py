from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, ForeignKey, Table, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship, Session
from typing import Generator
import enum

DATABASE_URL = "sqlite:///./space_station.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()




user_event_association = Table(
    'user_event_association',
    Base.metadata,
    Column('user_id', Integer, ForeignKey('user.id'), primary_key=True),
    Column('event_id', Integer, ForeignKey('event.id'), primary_key=True)
)

recommended_events_table = Table(
    'recommended_events',
    Base.metadata,
    Column('user_id', Integer, ForeignKey('user.id'), primary_key=True),
    Column('event_id', Integer, ForeignKey('event.id'), primary_key=True)
)


class RoleEnum(str, enum.Enum):
    """Enum for user roles"""
    CREW = "Crew"
    COMMANDER = "Commander"
    SCIENTIST = "Scientist"


class Role(Base):
    """Role model"""
    __tablename__ = "role"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    description = Column(Text)
    
    users = relationship("User", back_populates="role")


class Department(Base):
    """Department model"""
    __tablename__ = "department"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    description = Column(Text)
    
    events = relationship("Event", back_populates="department")


class User(Base):
    """User model - represents astronaut"""
    __tablename__ = "user"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    role_id = Column(Integer, ForeignKey('role.id'), nullable=False)
    
    role = relationship("Role", back_populates="users")
    events = relationship("Event", secondary=user_event_association, back_populates="participants")
    recommended_events = relationship("Event", secondary=recommended_events_table, back_populates="recommended_for_scientists")


class Event(Base):
    """Event model"""
    __tablename__ = "event"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    description = Column(Text)
    date = Column(DateTime, nullable=False)
    department_id = Column(Integer, ForeignKey('department.id'), nullable=False)
    priority = Column(String, default="Low") 
    
    department = relationship("Department", back_populates="events")
    participants = relationship("User", secondary=user_event_association, back_populates="events")
    recommended_for_scientists = relationship("User", secondary=recommended_events_table, back_populates="recommended_events")


def get_db() -> Generator:
    """Dependency to get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
