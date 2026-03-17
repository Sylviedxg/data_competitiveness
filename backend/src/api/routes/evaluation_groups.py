from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from pycore.api import success_response

from src.db.session import get_db
from src.db.models import User
from src.api.deps import get_current_user
from src.models.evaluation_group import EvalGroupCreate, EvalGroupUpdate
from src.repositories import evaluation_group as eg_repo

router = APIRouter(prefix="/api/v1/evaluation-groups", tags=["评估组管理"])


def _serialize(g) -> dict:
    return {
        "id": g.id,
        "name": g.name,
        "productIds": [gp.product_id for gp in (g.products or [])],
        "baselineSnapshotId": g.baseline_snapshot_id or "",
        "isDefault": g.is_default,
        "isArchived": g.is_archived,
        "createdAt": g.created_at.isoformat() if g.created_at else "",
    }


@router.get("")
async def list_groups(
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    profile_id = await eg_repo.get_default_profile_id(db)
    groups = await eg_repo.list_groups(db, profile_id)
    return success_response(data=[_serialize(g) for g in groups])


@router.post("")
async def create_group(
    body: EvalGroupCreate,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    profile_id = await eg_repo.get_default_profile_id(db)
    g = await eg_repo.create_group(db, profile_id, body.name, body.product_ids, body.baseline_snapshot_id)
    return success_response(data=_serialize(g))


@router.put("/{group_id}")
async def update_group(
    group_id: int,
    body: EvalGroupUpdate,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    g = await eg_repo.get_group(db, group_id)
    if not g:
        return JSONResponse(status_code=404, content={"success": False, "error": "评估组不存在"})
    g = await eg_repo.update_group(db, g, body.name, body.product_ids)
    return success_response(data=_serialize(g))


@router.put("/{group_id}/archive")
async def archive_group(
    group_id: int,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    g = await eg_repo.get_group(db, group_id)
    if not g:
        return JSONResponse(status_code=404, content={"success": False, "error": "评估组不存在"})
    g = await eg_repo.archive_group(db, g)
    return success_response(data=_serialize(g))


@router.delete("/{group_id}")
async def delete_group(
    group_id: int,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    g = await eg_repo.get_group(db, group_id)
    if not g:
        return JSONResponse(status_code=404, content={"success": False, "error": "评估组不存在"})
    await eg_repo.delete_group(db, g)
    return success_response(data={"id": group_id})
