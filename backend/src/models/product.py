from pydantic import BaseModel
from typing import Optional


class ProductCreate(BaseModel):
    name: str
    type: str
    description: str = ""


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    type: Optional[str] = None
    description: Optional[str] = None


class ProductOut(BaseModel):
    id: int
    name: str
    type: str
    description: str
    is_system: bool
    evaluation_group_count: int = 0
    created_at: str
    updated_at: str
