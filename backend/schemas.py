from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Any, Dict
from datetime import datetime

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    role_id: int

class UserOut(BaseModel):
    id: int
    email: EmailStr
    role_id: int
    is_active: bool

    class Config:
        from_attributes = True

class PolicyBase(BaseModel):
    name: str
    product: str
    start_date: datetime

class PolicyCreate(PolicyBase):
    pass

class PolicyOut(PolicyBase):
    id: int
    status: str
    created_by_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class PolicySectionCreate(BaseModel):
    name: str
    policy_id: int
    parent_id: Optional[int] = None
    order_index: int = 0

class PolicySectionOut(BaseModel):
    id: int
    name: str
    parent_id: Optional[int]
    policy_id: int
    order_index: int

    class Config:
        from_attributes = True

class PolicyFieldCreate(BaseModel):
    section_id: int
    name: str
    field_type: str
    options: Optional[List[str]] = None
    logic: Optional[str] = None
    note: Optional[str] = None
    value: Optional[str] = None

class PolicyFieldOut(BaseModel):
    id: int
    name: str
    field_type: str
    options: Optional[List[str]] = None
    logic: Optional[str] = None
    note: Optional[str] = None
    value: Optional[str] = None

    class Config:
        from_attributes = True

class NodeData(BaseModel):
    id: str
    type: str # 'condition' or 'group'
    operator: Optional[str] = None # 'AND', 'OR', '>', '<', '=='
    field: Optional[str] = None
    value: Optional[Any] = None
    children: Optional[List['NodeData']] = None

class RuleTreeSave(BaseModel):
    nodes: List[NodeData]
    policy_id: int

class SimulationRequest(BaseModel):
    payload: Dict[str, Any] # e.g. {"Age": 25, "Salary": 50000}

class SimulationResult(BaseModel):
    status: str # 'Pass' or 'Fail'
    matched_conditions: List[str]
    failed_conditions: List[str]
    execution_trace: List[Dict[str, Any]]
