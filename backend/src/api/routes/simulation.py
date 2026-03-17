from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional
from pycore.api import success_response

from src.db.session import get_db
from src.db.models import User, SimulationSnapshot
from src.api.deps import get_current_user

router = APIRouter(prefix="/api/v1/simulation", tags=["模拟推演"])


class SnapshotCreate(BaseModel):
    name: str
    evaluation_group_id: int
    adjustments: dict = {}
    original_overall: float = 0.0
    simulated_overall: float = 0.0
    note: str = ""


@router.get("/snapshots")
async def list_snapshots(
    group_id: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    stmt = select(SimulationSnapshot).order_by(SimulationSnapshot.created_at.desc())
    if group_id:
        stmt = stmt.where(SimulationSnapshot.evaluation_group_id == group_id)
    result = await db.execute(stmt)
    snapshots = result.scalars().all()
    return success_response(data=[
        {
            "id": s.id,
            "name": s.name,
            "evaluationGroupId": s.evaluation_group_id,
            "adjustments": s.adjustments,
            "originalOverall": s.original_overall,
            "simulatedOverall": s.simulated_overall,
            "note": s.note,
            "createdAt": s.created_at.isoformat() if s.created_at else "",
        }
        for s in snapshots
    ])


@router.post("/snapshots")
async def create_snapshot(
    body: SnapshotCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    s = SimulationSnapshot(
        name=body.name,
        evaluation_group_id=body.evaluation_group_id,
        adjustments=body.adjustments,
        original_overall=body.original_overall,
        simulated_overall=body.simulated_overall,
        note=body.note,
        created_by=user.id,
    )
    db.add(s)
    await db.flush()
    return success_response(data={"id": s.id, "name": s.name})
