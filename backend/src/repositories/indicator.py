from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.db.models import (
    Dimension, SubDimension, Indicator, IndicatorBaseline,
    ChangeLog, IndustryProfile,
)


async def get_default_profile_id(db: AsyncSession) -> int:
    result = await db.execute(select(IndustryProfile.id).where(IndustryProfile.is_default == True))
    return result.scalar_one()


async def get_indicator_tree(db: AsyncSession, profile_id: int) -> list[Dimension]:
    stmt = (
        select(Dimension)
        .where(Dimension.industry_profile_id == profile_id)
        .options(
            selectinload(Dimension.sub_dimensions)
            .selectinload(SubDimension.indicators)
            .selectinload(Indicator.baselines)
        )
        .order_by(Dimension.sort_order)
    )
    result = await db.execute(stmt)
    return list(result.scalars().unique().all())


async def create_sub_dimension(db: AsyncSession, **kwargs) -> SubDimension:
    sd = SubDimension(**kwargs)
    db.add(sd)
    await db.flush()
    return sd


async def create_indicator(db: AsyncSession, **kwargs) -> Indicator:
    ind = Indicator(**kwargs)
    db.add(ind)
    await db.flush()
    return ind


async def get_sub_dimension(db: AsyncSession, sd_id: int) -> SubDimension | None:
    result = await db.execute(select(SubDimension).where(SubDimension.id == sd_id))
    return result.scalar_one_or_none()


async def update_sub_dimension(db: AsyncSession, sd: SubDimension, updates: dict) -> SubDimension:
    for k, v in updates.items():
        if v is not None and hasattr(sd, k):
            setattr(sd, k, v)
    await db.flush()
    return sd


async def get_indicator(db: AsyncSession, indicator_id: int) -> Indicator | None:
    result = await db.execute(
        select(Indicator)
        .where(Indicator.id == indicator_id)
        .options(selectinload(Indicator.baselines))
    )
    return result.scalar_one_or_none()


async def update_indicator(db: AsyncSession, ind: Indicator, updates: dict) -> Indicator:
    for k, v in updates.items():
        if v is not None and hasattr(ind, k):
            setattr(ind, k, v)
    await db.flush()
    return ind


async def upsert_baseline(db: AsyncSession, indicator_id: int, data: dict, version: str) -> IndicatorBaseline:
    result = await db.execute(
        select(IndicatorBaseline)
        .where(IndicatorBaseline.indicator_id == indicator_id)
        .order_by(IndicatorBaseline.id.desc())
    )
    existing = result.scalar_one_or_none()

    if existing:
        for k, v in data.items():
            if hasattr(existing, k):
                setattr(existing, k, v)
        await db.flush()
        return existing

    bl = IndicatorBaseline(indicator_id=indicator_id, version=version, **data)
    db.add(bl)
    await db.flush()
    return bl


async def get_changelog(db: AsyncSession, entity_type: str, entity_id: int) -> list[ChangeLog]:
    result = await db.execute(
        select(ChangeLog)
        .where(ChangeLog.entity_type == entity_type, ChangeLog.entity_id == entity_id)
        .order_by(ChangeLog.created_at.desc())
        .limit(50)
    )
    return list(result.scalars().all())


async def get_all_changelog(db: AsyncSession, limit: int = 100) -> list[ChangeLog]:
    result = await db.execute(
        select(ChangeLog)
        .where(ChangeLog.entity_type.in_(["indicator", "sub_dimension", "baseline"]))
        .order_by(ChangeLog.created_at.desc())
        .limit(limit)
    )
    return list(result.scalars().all())


async def add_changelog(db: AsyncSession, entity_type: str, entity_id: int, action: str, diff: dict, operator: str = ""):
    log = ChangeLog(entity_type=entity_type, entity_id=entity_id, action=action, diff=diff, operator=operator)
    db.add(log)
    await db.flush()
