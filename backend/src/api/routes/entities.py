from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from pycore.api import success_response

from src.db.session import get_db
from src.db.models import User
from src.api.deps import get_current_user
from src.repositories import entity as entity_repo
from pydantic import BaseModel

router = APIRouter(prefix="/api/v1/entities", tags=["实体本体"])


class EntityCreate(BaseModel):
    name: str
    domain: str = "航空域"
    priority: str = "P1"
    attributes: list[str] = []


def _serialize_list_item(row: dict) -> dict:
    e = row["entity"]
    return {
        "id": e.id,
        "code": e.code,
        "name": e.name,
        "domain": e.domain,
        "priority": e.priority,
        "attributeCount": row["attr_count"],
        "indicatorCount": row["ind_count"],
        "version": e.version,
    }


@router.get("")
async def list_entities(
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    profile_id = await entity_repo.get_default_profile_id(db)
    rows = await entity_repo.list_entity_types(db, profile_id)
    return success_response(data=[_serialize_list_item(r) for r in rows])


@router.get("/{entity_id}")
async def get_entity_detail(
    entity_id: int,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    e = await entity_repo.get_entity_type(db, entity_id)
    if not e:
        return JSONResponse(status_code=404, content={"success": False, "error": "实体类型不存在"})

    relations = await entity_repo.get_entity_relations(db, entity_id)
    indicators = await entity_repo.get_entity_indicator_mappings(db, entity_id)

    return success_response(data={
        "id": e.id,
        "code": e.code,
        "name": e.name,
        "domain": e.domain,
        "priority": e.priority,
        "version": e.version,
        "attributes": [{"id": a.id, "name": a.name, "dataType": a.data_type, "category": a.category} for a in (e.attributes or [])],
        "relations": [
            {
                "id": r["relation"].id,
                "name": r["relation"].relation_name,
                "targetName": r["target"].name,
                "domain": r["target"].domain,
            }
            for r in relations
        ],
        "indicators": [
            {
                "code": ind.code,
                "name": ind.name,
                "measurementMethod": ind.measurement_method or "",
                "weight": ind.weight,
            }
            for ind in indicators
        ],
    })


@router.post("")
async def create_entity(
    body: EntityCreate,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    profile_id = await entity_repo.get_default_profile_id(db)
    count_result = await entity_repo.list_entity_types(db, profile_id)
    code = f"ENT-{len(count_result) + 1:03d}"
    e = await entity_repo.create_entity_type(db, profile_id, code, body.name, body.domain, body.priority, body.attributes)
    return success_response(data={"id": e.id, "code": e.code, "name": e.name})
