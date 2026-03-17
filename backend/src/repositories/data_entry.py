from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.db.models import (
    MeasuredValue, MeasuredValueHistory, Dimension, SubDimension, Indicator, IndicatorBaseline,
    EvaluationGroup, EvaluationGroupProduct, Product, IndustryProfile,
    InterviewSession, InterviewScore,
)


async def get_default_profile_id(db: AsyncSession) -> int:
    result = await db.execute(select(IndustryProfile.id).where(IndustryProfile.is_default == True))
    return result.scalar_one()


async def get_matrix_data(db: AsyncSession, group_id: int, profile_id: int) -> dict:
    gp_result = await db.execute(
        select(EvaluationGroupProduct.product_id)
        .where(EvaluationGroupProduct.group_id == group_id)
    )
    product_ids = [r[0] for r in gp_result.all()]

    p_result = await db.execute(select(Product).where(Product.id.in_(product_ids)).order_by(Product.id))
    products = list(p_result.scalars().all())

    dim_result = await db.execute(
        select(Dimension)
        .where(Dimension.industry_profile_id == profile_id)
        .options(
            selectinload(Dimension.sub_dimensions)
            .selectinload(SubDimension.indicators)
            .selectinload(Indicator.baselines)
        )
        .order_by(Dimension.sort_order)
    )
    dimensions = list(dim_result.scalars().unique().all())

    mv_result = await db.execute(
        select(MeasuredValue)
        .where(MeasuredValue.evaluation_group_id == group_id)
    )
    measured_values = list(mv_result.scalars().all())
    mv_map = {(mv.indicator_id, mv.product_id): mv for mv in measured_values}

    return {
        "products": products,
        "dimensions": dimensions,
        "mv_map": mv_map,
    }


async def upsert_measured_value(
    db: AsyncSession, group_id: int, product_id: int, indicator_id: int,
    value: float | None, status: str, username: str,
) -> MeasuredValue:
    result = await db.execute(
        select(MeasuredValue).where(
            MeasuredValue.evaluation_group_id == group_id,
            MeasuredValue.product_id == product_id,
            MeasuredValue.indicator_id == indicator_id,
        )
    )
    mv = result.scalar_one_or_none()

    if mv:
        old_val, old_status = mv.measured_value, mv.data_status
        mv.measured_value = value
        mv.data_status = status
        mv.collector = "手动"
        db.add(MeasuredValueHistory(
            measured_value_id=mv.id, old_value=old_val, new_value=value,
            old_status=old_status, new_status=status, changed_by=username,
        ))
    else:
        mv = MeasuredValue(
            evaluation_group_id=group_id, product_id=product_id, indicator_id=indicator_id,
            measured_value=value, data_status=status, collector="手动",
        )
        db.add(mv)

    await db.flush()
    return mv


async def list_sessions(db: AsyncSession) -> list[InterviewSession]:
    result = await db.execute(
        select(InterviewSession).order_by(InterviewSession.id.desc())
    )
    return list(result.scalars().all())


async def create_session(db: AsyncSession, name: str, date: str, group_id: int | None) -> InterviewSession:
    s = InterviewSession(name=name, interview_date=date, evaluation_group_id=group_id)
    db.add(s)
    await db.flush()
    return s


async def get_session_scores(db: AsyncSession, session_id: int) -> list[InterviewScore]:
    result = await db.execute(
        select(InterviewScore).where(InterviewScore.session_id == session_id)
    )
    return list(result.scalars().all())


async def add_score(db: AsyncSession, session_id: int, **kwargs) -> InterviewScore:
    score = InterviewScore(session_id=session_id, **kwargs)
    db.add(score)
    await db.flush()
    return score
