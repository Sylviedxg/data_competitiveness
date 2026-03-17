from pydantic import BaseModel
from typing import Optional


class SubDimensionCreate(BaseModel):
    dimension_id: int
    code: str
    name: str
    description: str = ""
    weight: float
    sort_order: int = 0


class IndicatorCreate(BaseModel):
    sub_dimension_id: int
    code: str
    name: str
    description: str = ""
    direction: str = "正向"
    weight: float
    measurement_method: str = ""
    owner: str = ""
    sort_order: int = 0


class SubDimensionUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    weight: Optional[float] = None


class IndicatorUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    direction: Optional[str] = None
    weight: Optional[float] = None
    measurement_method: Optional[str] = None
    owner: Optional[str] = None
    sort_order: Optional[int] = None


class BaselineUpdate(BaseModel):
    baseline_value: float
    source_name: str = ""
    source_url: str = ""
    update_cycle: str = "年度"
    ceiling_value: Optional[float] = None
    dynamic_best_value: Optional[float] = None
    dynamic_best_product_name: Optional[str] = None
    is_dynamic_best_active: bool = False
