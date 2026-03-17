from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from pycore.api import success_response

from src.db.session import get_db
from src.db.models import User
from src.api.deps import get_current_user
from src.services.score_engine import calculate_scores

router = APIRouter(prefix="/api/v1/scores", tags=["得分计算"])


@router.post("/recalculate")
async def recalculate(
    group_id: int = Query(...),
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    scores = await calculate_scores(db, group_id)
    return success_response(data=scores)
