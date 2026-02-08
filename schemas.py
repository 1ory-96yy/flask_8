from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import List, Optional

class RoleCreate(BaseModel):
    """Schema for creating a role"""
    name: str
    description: str


class RoleRead(BaseModel):
    """Schema for reading a role"""
    id: int
    name: str
    description: str
    
    class Config:
        from_attributes = True


class DepartmentCreate(BaseModel):
    """Schema for creating a department"""
    name: str
    description: str


class DepartmentRead(BaseModel):
    """Schema for reading a department"""
    id: int
    name: str
    description: str
    
    class Config:
        from_attributes = True


class DepartmentWithEvents(DepartmentRead):
    """Schema for reading a department with its events"""
    events: List['EventRead'] = []

class UserCreate(BaseModel):
    """Schema for creating a user"""
    name: str
    email: EmailStr
    role_id: int


class UserRead(BaseModel):
    """Schema for reading a user"""
    id: int
    name: str
    email: str
    role_id: int
    role: RoleRead
    
    class Config:
        from_attributes = True


class UserWithEvents(UserRead):
    """Schema for reading a user with their events"""
    events: List['EventRead'] = []

class EventCreate(BaseModel):
    """Schema for creating an event"""
    name: str
    description: str
    date: datetime
    department_id: int
    created_by_role_id: int


class EventRead(BaseModel):
    """Schema for reading an event"""
    id: int
    name: str
    description: str
    date: datetime
    department_id: int
    priority: str
    department: Optional[DepartmentRead] = None
    
    class Config:
        from_attributes = True


class EventWithParticipants(EventRead):
    """Schema for reading an event with its participants"""
    participants: List[UserRead] = []
    participant_count: int = 0


class EventWithRecommendations(EventRead):
    """Schema for event with recommended status"""
    participants: List[UserRead] = []
    participant_count: int = 0
    is_recommended: bool = False


class EventResponse(BaseModel):
    """Schema for returning events sorted by priority and date"""
    id: int
    name: str
    description: str
    date: datetime
    priority: str
    department: DepartmentRead
    participants: List[UserRead] = []
    participant_count: int = 0
    
    class Config:
        from_attributes = True

DepartmentWithEvents.model_rebuild()
UserWithEvents.model_rebuild()
EventWithParticipants.model_rebuild()
EventWithRecommendations.model_rebuild()
EventResponse.model_rebuild()
