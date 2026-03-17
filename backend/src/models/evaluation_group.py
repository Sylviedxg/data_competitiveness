from pydantic import BaseModel
from typing import Optional


class EvalGroupCreate(BaseModel):
    name: str
    product_ids: list[int]
    baseline_snapshot_id: str = ""


class EvalGroupUpdate(BaseModel):
    name: Optional[str] = None
    product_ids: Optional[list[int]] = None
