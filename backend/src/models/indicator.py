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
    # 新增计算相关字段
    normalization_method: str = "A"  # A=绝对值归一化, B=相对排名归一化
    ceiling_value: Optional[float] = None  # 天花板值(方式A使用)
    ceiling_unit: str = ""  # 天花板单位
    reverse_base: Optional[float] = None  # 反向基准值(反向指标使用)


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
    # 新增计算相关字段
    normalization_method: Optional[str] = None  # A=绝对值归一化, B=相对排名归一化
    ceiling_value: Optional[float] = None  # 天花板值(方式A使用)
    ceiling_unit: Optional[str] = None  # 天花板单位
    reverse_base: Optional[float] = None  # 反向基准值(反向指标使用)


class BaselineUpdate(BaseModel):
    baseline_value: float
    source_name: str = ""
    source_url: str = ""
    update_cycle: str = "年度"
    ceiling_value: Optional[float] = None
    dynamic_best_value: Optional[float] = None
    dynamic_best_product_name: Optional[str] = None
    is_dynamic_best_active: bool = False
