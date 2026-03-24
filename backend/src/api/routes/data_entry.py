from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional
from pycore.api import success_response

from src.db.session import get_db
from src.db.models import User
from src.api.deps import get_current_user
from src.repositories import data_entry as de_repo
from src.services.score_engine import calc_indicator_score

router = APIRouter(prefix="/api/v1/data-entry", tags=["数据录入"])


class ValueUpdate(BaseModel):
    evaluation_group_id: int
    product_id: int
    indicator_id: int
    measured_value: Optional[float] = None
    data_status: str = "collected"


@router.get("/matrix")
async def get_matrix(
    group_id: int = Query(...),
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    profile_id = await de_repo.get_default_profile_id(db)
    data = await de_repo.get_matrix_data(db, group_id, profile_id)

    products = data["products"]
    product_names = [p.name for p in products]
    product_ids = [p.id for p in products]
    mv_map = data["mv_map"]

    groups = []
    for dim in data["dimensions"]:
        rows = []
        for sd in sorted(dim.sub_dimensions, key=lambda s: s.sort_order):
            for ind in sorted(sd.indicators, key=lambda i: i.sort_order):
                bl = sorted(ind.baselines, key=lambda b: b.id, reverse=True) if ind.baselines else []
                baseline_val = bl[0].baseline_value if bl else None
                baseline_src = bl[0].source_name if bl else ""
                values = []
                for pid in product_ids:
                    mv = mv_map.get((ind.id, pid))
                    measured = mv.measured_value if mv and mv.data_status != "unavailable" else None
                    score = None
                    if measured is not None:
                        score = round(calc_indicator_score(measured, ind, None), 2) if calc_indicator_score(measured, ind, None) is not None else None
                    values.append({
                        "v": mv.measured_value if mv else None,
                        "s": mv.data_status if mv else "pending",
                        "mvId": mv.id if mv else None,
                        "collector": mv.collector if mv else None,
                        "score": score,
                    })
                rows.append({
                    "code": ind.code,
                    "name": ind.name,
                    "indicatorId": ind.id,
                    "direction": ind.direction,
                    "baseline": baseline_val,
                    "baselineSource": baseline_src,
                    "values": values,
                })
        if rows:
            groups.append({"dimension": f"{dim.code} {dim.name}", "rows": rows})

    return success_response(data={
        "productNames": product_names,
        "productIds": product_ids,
        "groups": groups,
    })


@router.put("/values")
async def update_value(
    body: ValueUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    mv = await de_repo.upsert_measured_value(
        db, body.evaluation_group_id, body.product_id, body.indicator_id,
        body.measured_value, body.data_status, user.username,
    )
    return success_response(data={"id": mv.id, "measuredValue": mv.measured_value, "dataStatus": mv.data_status})
