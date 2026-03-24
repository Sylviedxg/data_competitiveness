from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from pycore.api import success_response

from src.db.session import get_db
from src.db.models import User
from src.api.deps import get_current_user
from src.models.indicator import SubDimensionCreate, SubDimensionUpdate, IndicatorCreate, IndicatorUpdate, BaselineUpdate
from src.repositories import indicator as ind_repo

router = APIRouter(prefix="/api/v1/indicators", tags=["指标体系"])


def _serialize_baseline(bl) -> dict:
    return {
        "id": bl.id,
        "indicatorId": bl.indicator_id,
        "baselineValue": bl.baseline_value,
        "sourceName": bl.source_name or "",
        "sourceUrl": bl.source_url or "",
        "updateCycle": bl.update_cycle or "年度",
        "ceilingValue": bl.ceiling_value,
        "dynamicBestValue": bl.dynamic_best_value,
        "dynamicBestProductName": bl.dynamic_best_product_name,
        "isDynamicBestActive": bl.is_dynamic_best_active,
        "version": bl.version,
    }


def _serialize_indicator(ind) -> dict:
    baselines = sorted(ind.baselines, key=lambda b: b.id, reverse=True) if ind.baselines else []
    baseline = _serialize_baseline(baselines[0]) if baselines else None
    return {
        "id": ind.id,
        "subDimensionId": ind.sub_dimension_id,
        "code": ind.code,
        "name": ind.name,
        "description": ind.description or "",
        "direction": ind.direction,
        "weight": ind.weight,
        "measurementMethod": ind.measurement_method or "",
        "owner": ind.owner or "",
        "sortOrder": ind.sort_order,
        "baseline": baseline,
        # 新增计算相关字段
        "normalizationMethod": ind.normalization_method or "A",
        "ceilingValue": ind.ceiling_value,
        "ceilingUnit": ind.ceiling_unit or "",
        "reverseBase": ind.reverse_base,
    }


def _serialize_tree(dims) -> list[dict]:
    result = []
    for dim in dims:
        children = []
        for sd in sorted(dim.sub_dimensions, key=lambda s: s.sort_order):
            ind_children = []
            for ind in sorted(sd.indicators, key=lambda i: i.sort_order):
                ind_children.append({
                    "key": f"ind-{ind.id}",
                    "label": ind.name,
                    "code": ind.code,
                    "type": "indicator",
                    "weight": ind.weight,
                    "data": _serialize_indicator(ind),
                })
            children.append({
                "key": f"sd-{sd.id}",
                "label": sd.name,
                "code": sd.code,
                "type": "subDimension",
                "weight": sd.weight,
                "children": ind_children,
            })
        result.append({
            "key": f"dim-{dim.id}",
            "label": dim.name,
            "code": dim.code,
            "type": "dimension",
            "weight": dim.weight,
            "children": children,
        })
    return result


@router.get("/tree")
async def get_tree(
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    profile_id = await ind_repo.get_default_profile_id(db)
    dims = await ind_repo.get_indicator_tree(db, profile_id)
    return success_response(data=_serialize_tree(dims))


@router.post("/dimensions")
async def create_sub_dimension(
    body: SubDimensionCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    sd = await ind_repo.create_sub_dimension(
        db,
        dimension_id=body.dimension_id,
        code=body.code,
        name=body.name,
        description=body.description,
        weight=body.weight,
        sort_order=body.sort_order,
    )
    await ind_repo.add_changelog(db, "sub_dimension", sd.id, "create", body.model_dump(), user.username)
    return success_response(data={"id": sd.id, "code": sd.code, "name": sd.name})


@router.put("/dimensions/{sd_id}")
async def update_sub_dimension(
    sd_id: int,
    body: SubDimensionUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    sd = await ind_repo.get_sub_dimension(db, sd_id)
    if not sd:
        return JSONResponse(status_code=404, content={"success": False, "error": "二级维度不存在"})

    old = {k: getattr(sd, k) for k in body.model_dump(exclude_none=True)}
    sd = await ind_repo.update_sub_dimension(db, sd, body.model_dump(exclude_none=True))
    new = {k: getattr(sd, k) for k in body.model_dump(exclude_none=True)}
    if old != new:
        await ind_repo.add_changelog(db, "sub_dimension", sd.id, "update", {"old": old, "new": new}, user.username)

    return success_response(data={"id": sd.id, "code": sd.code, "name": sd.name, "weight": sd.weight})


@router.post("")
async def create_indicator(
    body: IndicatorCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    ind = await ind_repo.create_indicator(
        db,
        sub_dimension_id=body.sub_dimension_id,
        code=body.code,
        name=body.name,
        description=body.description,
        direction=body.direction,
        weight=body.weight,
        measurement_method=body.measurement_method,
        owner=body.owner,
        sort_order=body.sort_order,
    )
    await ind_repo.add_changelog(db, "indicator", ind.id, "create", body.model_dump(), user.username)
    return success_response(data={"id": ind.id, "code": ind.code, "name": ind.name})


@router.put("/{indicator_id}")
async def update_indicator(
    indicator_id: int,
    body: IndicatorUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    ind = await ind_repo.get_indicator(db, indicator_id)
    if not ind:
        return JSONResponse(status_code=404, content={"success": False, "error": "指标不存在"})

    old = {k: getattr(ind, k) for k in body.model_dump(exclude_none=True)}
    ind = await ind_repo.update_indicator(db, ind, body.model_dump(exclude_none=True))
    new = {k: getattr(ind, k) for k in body.model_dump(exclude_none=True)}
    if old != new:
        await ind_repo.add_changelog(db, "indicator", ind.id, "update", {"old": old, "new": new}, user.username)

    return success_response(data=_serialize_indicator(ind))


@router.put("/{indicator_id}/baseline")
async def update_baseline(
    indicator_id: int,
    body: BaselineUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    ind = await ind_repo.get_indicator(db, indicator_id)
    if not ind:
        return JSONResponse(status_code=404, content={"success": False, "error": "指标不存在"})

    bl = await ind_repo.upsert_baseline(db, indicator_id, body.model_dump(), "BL-2026-01-001")
    await ind_repo.add_changelog(db, "baseline", bl.id, "update", body.model_dump(), user.username)
    return success_response(data=_serialize_baseline(bl))


@router.get("/changelog/all")
async def get_all_changelog(
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    logs = await ind_repo.get_all_changelog(db)
    items = [_serialize_changelog(log) for log in logs]
    return success_response(data=items)


@router.get("/{indicator_id}/changelog")
async def get_changelog(
    indicator_id: int,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    logs = await ind_repo.get_changelog(db, "indicator", indicator_id)
    items = [_serialize_changelog(log) for log in logs]
    return success_response(data=items)


def _serialize_changelog(log) -> dict:
    action_labels = {"create": "创建", "update": "更新"}
    type_labels = {"indicator": "指标", "sub_dimension": "二级维度", "baseline": "基线"}
    return {
        "id": log.id,
        "entityType": type_labels.get(log.entity_type, log.entity_type),
        "action": action_labels.get(log.action, log.action),
        "diff": log.diff,
        "operator": log.operator,
        "createdAt": log.created_at.isoformat() if log.created_at else "",
    }
