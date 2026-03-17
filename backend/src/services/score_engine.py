"""
得分计算引擎：
- 三级得分 = MIN(实测值/基线值, 1) * 100（正向）
- 反向指标：三级得分 = MIN(基线值/实测值, 1) * 100
- 权重归一化（剔除 unavailable 指标）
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


def calc_indicator_score(measured: float | None, baseline: float, direction: str) -> float | None:
    if measured is None or baseline <= 0:
        return None
    if direction == "正向":
        return min(measured / baseline, 1.0) * 100
    else:
        if measured <= 0:
            return 100.0
        return min(baseline / measured, 1.0) * 100


def weighted_average(items: list[tuple[float | None, float]]) -> float | None:
    """items: [(score, weight), ...] — 跳过 None 值，权重归一化"""
    valid = [(s, w) for s, w in items if s is not None and w > 0]
    if not valid:
        return None
    total_weight = sum(w for _, w in valid)
    if total_weight <= 0:
        return None
    return sum(s * w / total_weight for s, w in valid)


async def calculate_scores(db: AsyncSession, group_id: int) -> dict:
    """计算评估组下所有产品的完整得分"""
    profile_id = await get_default_profile_id(db)

    gp_result = await db.execute(
        select(EvaluationGroupProduct.product_id)
        .where(EvaluationGroupProduct.group_id == group_id)
    )
    product_ids = [r[0] for r in gp_result.all()]

    p_result = await db.execute(select(Product).where(Product.id.in_(product_ids)))
    products = {p.id: p for p in p_result.scalars().all()}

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

    mv_result = await db.execute(
        select(MeasuredValue)
        .where(MeasuredValue.evaluation_group_id == group_id)
    )
    mv_map = {}
    for mv in mv_result.scalars().all():
        mv_map[(mv.indicator_id, mv.product_id)] = mv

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
                    bl = sorted(ind.baselines, key=lambda b: b.id, reverse=True)
                    baseline_val = bl[0].baseline_value if bl else 0
                    score = calc_indicator_score(measured, baseline_val, ind.direction)
                    ind_scores.append((score, ind.weight))

                sub_score = weighted_average(ind_scores)
                sub_scores.append((sub_score, sd.weight))

            dim_score = weighted_average(sub_scores)
            dim_scores.append({
                "code": dim.code,
                "name": dim.name,
                "weight": dim.weight,
                "score": round(dim_score, 2) if dim_score is not None else None,
            })

        overall_items = [(d["score"], d["weight"]) for d in dim_scores]
        overall = weighted_average(overall_items)

        result[product_name] = {
            "productId": pid,
            "overall": round(overall, 2) if overall is not None else None,
            "dimensions": dim_scores,
        }

    return result
