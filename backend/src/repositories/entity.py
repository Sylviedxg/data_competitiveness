from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.db.models import (
    EntityType, EntityAttribute, EntityRelation, EntityIndicatorMap,
    Indicator, IndustryProfile,
)


async def get_default_profile_id(db: AsyncSession) -> int:
    result = await db.execute(select(IndustryProfile.id).where(IndustryProfile.is_default == True))
    return result.scalar_one()


async def list_entity_types(db: AsyncSession, profile_id: int) -> list[dict]:
    stmt = (
        select(
            EntityType,
            func.count(EntityAttribute.id).label("attr_count"),
            func.count(EntityIndicatorMap.id).label("ind_count"),
        )
        .outerjoin(EntityAttribute, EntityAttribute.entity_type_id == EntityType.id)
        .outerjoin(EntityIndicatorMap, EntityIndicatorMap.entity_type_id == EntityType.id)
        .where(EntityType.industry_profile_id == profile_id)
        .group_by(EntityType.id)
        .order_by(EntityType.id)
    )
    result = await db.execute(stmt)
    rows = result.all()
    return [{"entity": r[0], "attr_count": r[1], "ind_count": r[2]} for r in rows]


async def get_entity_type(db: AsyncSession, entity_id: int) -> EntityType | None:
    result = await db.execute(
        select(EntityType)
        .where(EntityType.id == entity_id)
        .options(selectinload(EntityType.attributes))
    )
    return result.scalar_one_or_none()


async def get_entity_relations(db: AsyncSession, entity_id: int) -> list[dict]:
    stmt = (
        select(EntityRelation, EntityType)
        .join(EntityType, EntityType.id == EntityRelation.target_entity_type_id)
        .where(EntityRelation.source_entity_type_id == entity_id)
    )
    result = await db.execute(stmt)
    rows = result.all()
    return [{"relation": r[0], "target": r[1]} for r in rows]


async def get_entity_indicator_mappings(db: AsyncSession, entity_id: int) -> list[Indicator]:
    stmt = (
        select(Indicator)
        .join(EntityIndicatorMap, EntityIndicatorMap.indicator_id == Indicator.id)
        .where(EntityIndicatorMap.entity_type_id == entity_id)
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def create_entity_type(db: AsyncSession, profile_id: int, code: str, name: str, domain: str, priority: str, attributes: list[str]) -> EntityType:
    e = EntityType(code=code, name=name, domain=domain, priority=priority, industry_profile_id=profile_id)
    db.add(e)
    await db.flush()
    for attr_name in attributes:
        db.add(EntityAttribute(entity_type_id=e.id, name=attr_name))
    await db.flush()
    return e
