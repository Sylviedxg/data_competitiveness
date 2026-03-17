from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.db.models import EvaluationGroup, EvaluationGroupProduct, IndustryProfile


async def get_default_profile_id(db: AsyncSession) -> int:
    result = await db.execute(select(IndustryProfile.id).where(IndustryProfile.is_default == True))
    return result.scalar_one()


async def list_groups(db: AsyncSession, profile_id: int) -> list[EvaluationGroup]:
    result = await db.execute(
        select(EvaluationGroup)
        .where(EvaluationGroup.industry_profile_id == profile_id)
        .options(selectinload(EvaluationGroup.products))
        .order_by(EvaluationGroup.id)
    )
    return list(result.scalars().unique().all())


async def get_group(db: AsyncSession, group_id: int) -> EvaluationGroup | None:
    result = await db.execute(
        select(EvaluationGroup)
        .where(EvaluationGroup.id == group_id)
        .options(selectinload(EvaluationGroup.products))
    )
    return result.scalar_one_or_none()


async def create_group(db: AsyncSession, profile_id: int, name: str, product_ids: list[int], baseline_snapshot_id: str = "") -> EvaluationGroup:
    g = EvaluationGroup(name=name, industry_profile_id=profile_id, baseline_snapshot_id=baseline_snapshot_id)
    db.add(g)
    await db.flush()
    for pid in product_ids:
        db.add(EvaluationGroupProduct(group_id=g.id, product_id=pid))
    await db.flush()
    result = await db.execute(
        select(EvaluationGroup)
        .where(EvaluationGroup.id == g.id)
        .options(selectinload(EvaluationGroup.products))
    )
    return result.scalar_one()


async def update_group(db: AsyncSession, group: EvaluationGroup, name: str | None, product_ids: list[int] | None) -> EvaluationGroup:
    if name is not None:
        group.name = name
    if product_ids is not None:
        await db.execute(delete(EvaluationGroupProduct).where(EvaluationGroupProduct.group_id == group.id))
        for pid in product_ids:
            db.add(EvaluationGroupProduct(group_id=group.id, product_id=pid))
    await db.flush()
    result = await db.execute(
        select(EvaluationGroup)
        .where(EvaluationGroup.id == group.id)
        .options(selectinload(EvaluationGroup.products))
    )
    return result.scalar_one()


async def archive_group(db: AsyncSession, group: EvaluationGroup) -> EvaluationGroup:
    group.is_archived = not group.is_archived
    await db.flush()
    return group


async def delete_group(db: AsyncSession, group: EvaluationGroup):
    await db.delete(group)
    await db.flush()
