from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from pycore.api import success_response

from src.db.session import get_db
from src.db.models import User
from src.api.deps import get_current_user
from src.models.product import ProductCreate, ProductUpdate
from src.repositories import product as product_repo

router = APIRouter(prefix="/api/v1/products", tags=["产品管理"])


def _serialize(p, group_count: int = 0) -> dict:
    return {
        "id": p.id,
        "name": p.name,
        "type": p.type,
        "description": p.description or "",
        "isSystem": p.is_system,
        "evaluationGroupCount": group_count,
        "createdAt": p.created_at.isoformat() if p.created_at else "",
        "updatedAt": p.updated_at.isoformat() if p.updated_at else "",
    }


@router.get("")
async def list_products(
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    profile_id = await product_repo.get_default_profile_id(db)
    rows = await product_repo.list_products(db, profile_id)
    items = [_serialize(r["product"], r["group_count"]) for r in rows]
    return success_response(data=items)


@router.post("")
async def create_product(
    body: ProductCreate,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    profile_id = await product_repo.get_default_profile_id(db)
    p = await product_repo.create_product(db, profile_id, body.name, body.type, body.description)
    return success_response(data=_serialize(p))


@router.put("/{product_id}")
async def update_product(
    product_id: int,
    body: ProductUpdate,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    p = await product_repo.get_product(db, product_id)
    if not p:
        return JSONResponse(status_code=404, content={"success": False, "error": "产品不存在"})
    p = await product_repo.update_product(db, p, body.name, body.type, body.description)
    return success_response(data=_serialize(p))


@router.delete("/{product_id}")
async def delete_product(
    product_id: int,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    p = await product_repo.get_product(db, product_id)
    if not p:
        return JSONResponse(status_code=404, content={"success": False, "error": "产品不存在"})
    if p.is_system:
        return JSONResponse(status_code=400, content={"success": False, "error": "系统产品不可删除"})
    await product_repo.delete_product(db, p)
    return success_response(data={"id": product_id})
