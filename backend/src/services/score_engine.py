"""
得分计算引擎：
根据指标计算明细文档实现两种归一化方式：
- 方式A：绝对值归一化（有天花板）Score = 实测值/天花板 × 100
- 方式B：相对排名归一化（无天花板）Score = 实测值/组内最大值 × 100
- 反向指标：Score = max((1 - 原始值/反向基准值) × 100, 0)
- 缺失值跳过，不计入分母
- 逐层聚合：三级→二级→一级→综合指数
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.db.models import (
    Dimension, SubDimension, Indicator, IndicatorBaseline,
    MeasuredValue, EvaluationGroupProduct, Product, IndustryProfile,
)


async def get_default_profile_id(db: AsyncSession) -> int:
    result = await db.execute(select(IndustryProfile.id).where(IndustryProfile.is_default == True))
    return result.scalar_one()


def calc_indicator_score_method_a(
    measured: float | None,
    ceiling: float | None,
    direction: str,
    reverse_base: float | None
) -> float | None:
    """
    方式A：绝对值归一化（有天花板）
    - 正向指标：Score = min(实测值/天花板, 1) × 100
    - 反向指标：Score = max((1 - 实测值/反向基准值) × 100, 0)
    """
    if measured is None:
        return None
    
    if direction == "逆向":
        # 反向指标使用反向基准值计算
        if reverse_base is None or reverse_base <= 0:
            return None
        score = max((1 - measured / reverse_base) * 100, 0)
        return min(score, 100)
    else:
        # 正向指标使用天花板值计算
        if ceiling is None or ceiling <= 0:
            return None
        return min(measured / ceiling, 1.0) * 100


def calc_indicator_score_method_b(
    measured: float | None,
    group_max: float | None,
    direction: str
) -> float | None:
    """
    方式B：相对排名归一化（无天花板）
    - 正向指标：Score = 实测值/组内最大值 × 100
    - 反向指标（相对排名）：Score = 组内最小值/实测值 × 100
    """
    if measured is None or group_max is None or group_max <= 0:
        return None
    
    if direction == "逆向":
        # 反向相对排名：最小值得100分
        # 这里group_max实际上应该传入group_min
        if measured <= 0:
            return 100.0
        return min(group_max / measured, 1.0) * 100
    else:
        return min(measured / group_max, 1.0) * 100


def calc_indicator_score(
    measured: float | None,
    indicator: "Indicator",
    group_values: list[float] | None = None
) -> float | None:
    """
    根据指标的归一化方式计算得分
    - indicator: 指标对象，包含 normalization_method, ceiling_value, direction, reverse_base
    - group_values: 方式B需要的评估组内所有产品的实测值列表
    """
    if measured is None:
        return None
    
    if indicator.normalization_method == "A":
        return calc_indicator_score_method_a(
            measured,
            indicator.ceiling_value,
            indicator.direction,
            indicator.reverse_base
        )
    else:  # 方式B
        if not group_values:
            return None
        valid_values = [v for v in group_values if v is not None]
        if not valid_values:
            return None
        
        if indicator.direction == "逆向":
            # 反向相对排名：最小值得100分
            group_min = min(valid_values)
            return calc_indicator_score_method_b(measured, group_min, indicator.direction)
        else:
            group_max = max(valid_values)
            return calc_indicator_score_method_b(measured, group_max, indicator.direction)


def weighted_average(items: list[tuple[float | None, float]]) -> tuple[float | None, int, int]:
    """
    items: [(score, weight), ...] — 跳过 None 值，权重归一化
    返回: (加权平均分, 有效指标数, 总指标数)
    """
    total_count = len(items)
    valid = [(s, w) for s, w in items if s is not None and w > 0]
    valid_count = len(valid)
    
    if not valid:
        return None, valid_count, total_count
    total_weight = sum(w for _, w in valid)
    if total_weight <= 0:
        return None, valid_count, total_count
    return sum(s * w / total_weight for s, w in valid), valid_count, total_count


def simple_average(items: list[tuple[float | None, float]]) -> tuple[float | None, int, int]:
    """
    等权重平均（当前版本V1.0采用等权重）
    items: [(score, weight), ...] — 跳过 None 值
    返回: (平均分, 有效指标数, 总指标数)
    """
    total_count = len(items)
    valid_scores = [s for s, _ in items if s is not None]
    valid_count = len(valid_scores)
    
    if not valid_scores:
        return None, valid_count, total_count
    return sum(valid_scores) / len(valid_scores), valid_count, total_count


async def calculate_scores(db: AsyncSession, group_id: int) -> dict:
    """
    计算评估组下所有产品的完整得分
    实现文档中的计算规则：
    - 方式A/B归一化
    - 反向指标处理
    - 缺失值跳过
    - 等权重聚合（V1.0）
    """
    profile_id = await get_default_profile_id(db)

    # 获取评估组内的产品
    gp_result = await db.execute(
        select(EvaluationGroupProduct.product_id)
        .where(EvaluationGroupProduct.group_id == group_id)
    )
    product_ids = [r[0] for r in gp_result.all()]

    p_result = await db.execute(select(Product).where(Product.id.in_(product_ids)))
    products = {p.id: p for p in p_result.scalars().all()}

    # 获取维度树
    dim_result = await db.execute(
        select(Dimension)
        .where(Dimension.industry_profile_id == profile_id)
        .options(
            selectinload(Dimension.sub_dimensions)
            .selectinload(SubDimension.indicators)
            .selectinload(Indicator.baselines)
        )
        .order_by(Dimension.sort_order)
    )
    dimensions = list(dim_result.scalars().unique().all())

    # 获取所有实测值
    mv_result = await db.execute(
        select(MeasuredValue)
        .where(MeasuredValue.evaluation_group_id == group_id)
    )
    mv_map = {}
    for mv in mv_result.scalars().all():
        mv_map[(mv.indicator_id, mv.product_id)] = mv

    # 预先收集每个指标在所有产品中的实测值（用于方式B计算）
    indicator_group_values = {}
    for dim in dimensions:
        for sd in dim.sub_dimensions:
            for ind in sd.indicators:
                values = []
                for pid in product_ids:
                    mv = mv_map.get((ind.id, pid))
                    if mv and mv.data_status != "unavailable" and mv.measured_value is not None:
                        values.append(mv.measured_value)
                indicator_group_values[ind.id] = values

    result = {}
    for pid in product_ids:
        product_name = products[pid].name if pid in products else str(pid)
        dim_scores = []

        for dim in dimensions:
            sub_scores = []
            for sd in sorted(dim.sub_dimensions, key=lambda s: s.sort_order):
                ind_scores = []
                for ind in sorted(sd.indicators, key=lambda i: i.sort_order):
                    mv = mv_map.get((ind.id, pid))
                    measured = mv.measured_value if mv and mv.data_status != "unavailable" else None
                    
                    # 使用新的计算函数
                    group_values = indicator_group_values.get(ind.id, [])
                    score = calc_indicator_score(measured, ind, group_values)
                    ind_scores.append((score, ind.weight))

                # 等权重平均（V1.0）
                sub_score, valid_ind, total_ind = simple_average(ind_scores)
                sub_scores.append((sub_score, sd.weight))

            dim_score, valid_sub, total_sub = simple_average(sub_scores)
            
            # 计算数据完整性警示
            completeness_ratio = valid_sub / total_sub if total_sub > 0 else 0
            warning = completeness_ratio < 0.5  # 有效二级维度数 < 50% 时警示
            
            dim_scores.append({
                "code": dim.code,
                "name": dim.name,
                "weight": dim.weight,
                "score": round(dim_score, 2) if dim_score is not None else None,
                "validCount": valid_sub,
                "totalCount": total_sub,
                "warning": warning,
            })

        overall_items = [(d["score"], d["weight"]) for d in dim_scores]
        overall, valid_dims, total_dims = simple_average(overall_items)

        result[product_name] = {
            "productId": pid,
            "overall": round(overall, 2) if overall is not None else None,
            "dimensions": dim_scores,
            "validDimensions": valid_dims,
            "totalDimensions": total_dims,
        }

    return result
