from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.db.models import DataSource, DataSourceIndicatorMap, Indicator, EntityType, IndustryProfile


async def get_default_profile_id(db: AsyncSession) -> int:
    result = await db.execute(select(IndustryProfile.id).where(IndustryProfile.is_default == True))
    return result.scalar_one()


async def list_datasources(db: AsyncSession, profile_id: int) -> list[dict]:
    stmt = (
        select(DataSource, EntityType.name.label("entity_name"))
        .outerjoin(EntityType, EntityType.id == DataSource.entity_type_id)
        .where(DataSource.industry_profile_id == profile_id)
        .order_by(DataSource.id)
    )
    result = await db.execute(stmt)
    rows = result.all()
    return [{"ds": r[0], "entity_name": r[1] or ""} for r in rows]


async def get_datasource(db: AsyncSession, ds_id: int) -> DataSource | None:
    result = await db.execute(select(DataSource).where(DataSource.id == ds_id))
    return result.scalar_one_or_none()


async def get_datasource_indicators(db: AsyncSession, ds_id: int) -> list[Indicator]:
    stmt = (
        select(Indicator)
        .join(DataSourceIndicatorMap, DataSourceIndicatorMap.indicator_id == Indicator.id)
        .where(DataSourceIndicatorMap.datasource_id == ds_id)
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def create_datasource(db: AsyncSession, profile_id: int, **kwargs) -> DataSource:
    ds = DataSource(industry_profile_id=profile_id, **kwargs)
    db.add(ds)
    await db.flush()
    return ds
