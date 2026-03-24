from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from pycore.api import success_response

from src.db.session import get_db
from src.db.models import (
    User, Dimension, SubDimension, Indicator, IndicatorBaseline,
    MeasuredValue, EvaluationGroupProduct, Product, IndustryProfile,
)
from src.api.deps import get_current_user
from src.services.score_engine import calculate_scores, get_default_profile_id

router = APIRouter(prefix="/api/v1/dashboard", tags=["竞争力大盘"])


@router.get("/overview")
async def overview(
    group_id: int = Query(...),
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    scores = await calculate_scores(db, group_id)

    dimension_scores = []
    product_names = list(scores.keys())
    if product_names:
        first = scores[product_names[0]]
        for dim in first["dimensions"]:
            row = {
                "dimensionCode": dim["code"],
                "dimensionName": dim["name"],
                "weight": dim["weight"],
                "scores": {},
            }
            for pname in product_names:
                p_dim = next((d for d in scores[pname]["dimensions"] if d["code"] == dim["code"]), None)
                row["scores"][pname] = p_dim["score"] if p_dim else None
            dimension_scores.append(row)

    overall_scores = {pname: scores[pname]["overall"] for pname in product_names}

    return success_response(data={
        "productNames": product_names,
        "overallScores": overall_scores,
        "dimensionScores": dimension_scores,
    })


@router.get("/heatmap")
async def heatmap(
    group_id: int = Query(...),
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    scores = await calculate_scores(db, group_id)
    cells = []
    for pname, pdata in scores.items():
        for dim in pdata["dimensions"]:
            cells.append({
                "product": pname,
                "dimension": dim["code"],
                "score": dim["score"],
            })
    return success_response(data=cells)


@router.get("/trend")
async def trend(
    group_id: int = Query(...),
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    # MVP: 返回当前得分作为单点趋势
    scores = await calculate_scores(db, group_id)
    from datetime import datetime
    now = datetime.utcnow().strftime("%Y-%m")
    values = {pname: pdata["overall"] or 0 for pname, pdata in scores.items()}
    return success_response(data=[{"date": now, "values": values}])


@router.get("/drill-down/{dim_code}")
async def drill_down(
    dim_code: str,
    group_id: int = Query(...),
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    profile_id = await get_default_profile_id(db)

    dim_result = await db.execute(
        select(Dimension)
        .where(Dimension.industry_profile_id == profile_id, Dimension.code == dim_code)
        .options(
            selectinload(Dimension.sub_dimensions)
            .selectinload(SubDimension.indicators)
            .selectinload(Indicator.baselines)
        )
    )
    dim = dim_result.scalar_one_or_none()
    if not dim:
        return success_response(data=None)

    # Get 旌旗 product measured values
    gp_result = await db.execute(
        select(EvaluationGroupProduct.product_id)
        .where(EvaluationGroupProduct.group_id == group_id)
    )
    product_ids = [r[0] for r in gp_result.all()]
    jq_pid = product_ids[0] if product_ids else None

    mv_result = await db.execute(
        select(MeasuredValue)
        .where(MeasuredValue.evaluation_group_id == group_id)
    )
    mv_map = {(mv.indicator_id, mv.product_id): mv for mv in mv_result.scalars().all()}

    scores_data = await calculate_scores(db, group_id)
    first_product = list(scores_data.keys())[0] if scores_data else None
    dim_score_val = None
    if first_product:
        for d in scores_data[first_product]["dimensions"]:
            if d["code"] == dim_code:
                dim_score_val = d["score"]
                break

    sub_dims = []
    for sd in sorted(dim.sub_dimensions, key=lambda s: s.sort_order):
        indicators = []
        for ind in sorted(sd.indicators, key=lambda i: i.sort_order):
            bl = sorted(ind.baselines, key=lambda b: b.id, reverse=True)
            baseline = bl[0] if bl else None
            mv = mv_map.get((ind.id, jq_pid)) if jq_pid else None

            measured_val = mv.measured_value if mv and mv.data_status != "unavailable" else None
            bl_val = baseline.baseline_value if baseline else 0
            from src.services.score_engine import calc_indicator_score_method_a, calc_indicator_score_method_b
            # 根据归一化方式计算得分
            if ind.normalization_method == "A":
                score = calc_indicator_score_method_a(measured_val, ind.ceiling_value, ind.direction, ind.reverse_base)
            else:
                # 方式B需要组内最大值，这里简化处理
                score = calc_indicator_score_method_b(measured_val, measured_val, ind.direction) if measured_val else None

            indicators.append({
                "code": ind.code,
                "name": ind.name,
                "score": round(score, 2) if score is not None else None,
                "measuredValue": measured_val,
                "baselineValue": bl_val,
                "baselineType": baseline.source_name if baseline else "",
                "isDynamicBest": baseline.is_dynamic_best_active if baseline else False,
                "dataStatus": mv.data_status if mv else "pending",
            })
        sub_dims.append({
            "code": sd.code,
            "name": sd.name,
            "weight": sd.weight,
            "indicators": indicators,
        })

    return success_response(data={
        "dimensionCode": dim.code,
        "dimensionName": dim.name,
        "dimensionScore": dim_score_val,
        "dimensionWeight": dim.weight,
        "subDimensions": sub_dims,
    })
