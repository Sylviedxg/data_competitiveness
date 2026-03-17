from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional
from pycore.api import success_response

from src.db.session import get_db
from src.db.models import User, EntityType
from src.api.deps import get_current_user
from src.repositories import datasource as ds_repo

router = APIRouter(prefix="/api/v1/datasources", tags=["数据源台账"])


class DatasourceCreate(BaseModel):
    name: str
    url: str = ""
    source_type: str = "公开免费"
    entity_type_id: Optional[int] = None
    update_frequency: str = "不定期"
    business_value_rating: int = 3
    quality_rating: int = 3


def _serialize(ds, entity_name: str = "") -> dict:
    return {
        "id": ds.id,
        "name": ds.name,
        "url": ds.url or "",
        "entityTypeName": entity_name,
        "sourceType": ds.source_type or "公开免费",
        "accessStatus": ds.access_status or "待接入",
        "updateFrequency": ds.update_frequency or "不定期",
        "businessValueRating": ds.business_value_rating or 3,
        "qualityRating": ds.quality_rating or 3,
    }


@router.get("")
async def list_datasources(
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    profile_id = await ds_repo.get_default_profile_id(db)
    rows = await ds_repo.list_datasources(db, profile_id)
    return success_response(data=[_serialize(r["ds"], r["entity_name"]) for r in rows])


@router.get("/{ds_id}")
async def get_datasource(
    ds_id: int,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    ds = await ds_repo.get_datasource(db, ds_id)
    if not ds:
        return JSONResponse(status_code=404, content={"success": False, "error": "数据源不存在"})

    indicators = await ds_repo.get_datasource_indicators(db, ds_id)
    data = _serialize(ds)
    data["indicators"] = [
        {"code": ind.code, "name": ind.name, "weight": ind.weight}
        for ind in indicators
    ]
    return success_response(data=data)


@router.post("")
async def create_datasource(
    body: DatasourceCreate,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    profile_id = await ds_repo.get_default_profile_id(db)
    ds = await ds_repo.create_datasource(
        db, profile_id,
        name=body.name,
        url=body.url,
        source_type=body.source_type,
        entity_type_id=body.entity_type_id,
        update_frequency=body.update_frequency,
        business_value_rating=body.business_value_rating,
        quality_rating=body.quality_rating,
    )
    return success_response(data=_serialize(ds))
