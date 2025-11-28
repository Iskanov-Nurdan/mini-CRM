from pydantic import BaseModel
from typing import Optional, List

class OperatorBase(BaseModel):
    name: str
    active: Optional[bool] = True
    max_active_leads: Optional[int] = 5

class OperatorCreate(OperatorBase):
    pass

class OperatorRead(OperatorBase):
    id: int
    class Config:
        orm_mode = True

class SourceBase(BaseModel):
    name: str

class SourceCreate(SourceBase):
    pass

class SourceRead(SourceBase):
    id: int
    class Config:
        orm_mode = True

class OperatorSourceAssign(BaseModel):
    operator_id: int
    weight: int

class LeadCreate(BaseModel):
    external_id: str
    name: Optional[str] = None

class LeadRead(BaseModel):
    id: int
    external_id: str
    name: Optional[str] = None
    class Config:
        orm_mode = True

class ContactCreate(BaseModel):
    external_id: str 
    source_name: str
    payload: Optional[str] = None

class ContactRead(BaseModel):
    id: int
    lead: LeadRead
    source: Optional[SourceRead]
    operator: Optional[OperatorRead]
    payload: Optional[str]
    active: bool
    class Config:
        orm_mode = True
