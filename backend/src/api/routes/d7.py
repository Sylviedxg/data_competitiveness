from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional
from pycore.api import success_response

from src.db.session import get_db
from src.db.models import User
from src.api.deps import get_current_user
from src.repositories import data_entry as de_repo

router = APIRouter(prefix="/api/v1/d7", tags=["D7 打分"])


class SessionCreate(BaseModel):
    name: str
    interview_date: str
    evaluation_group_id: Optional[int] = None


class ScoreCreate(BaseModel):
    respondent_name: str
    respondent_role: str = ""
    d7_1: int
    d7_2: int
    d7_3: int
    d7_4: int
    d7_5: int


@router.get("/sessions")
async def list_sessions(
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    sessions = await de_repo.list_sessions(db)
    return success_response(data=[
        {
            "id": s.id,
            "name": s.name,
            "interviewDate": s.interview_date,
        }
        for s in sessions
    ])


@router.post("/sessions")
async def create_session(
    body: SessionCreate,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    s = await de_repo.create_session(db, body.name, body.interview_date, body.evaluation_group_id)
    return success_response(data={"id": s.id, "name": s.name, "interviewDate": s.interview_date})


@router.get("/sessions/{session_id}/scores")
async def get_scores(
    session_id: int,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    scores = await de_repo.get_session_scores(db, session_id)
    return success_response(data=[
        {
            "id": sc.id,
            "sessionId": sc.session_id,
            "respondentName": sc.respondent_name,
            "respondentRole": sc.respondent_role or "",
            "d7_1": sc.d7_1,
            "d7_2": sc.d7_2,
            "d7_3": sc.d7_3,
            "d7_4": sc.d7_4,
            "d7_5": sc.d7_5,
        }
        for sc in scores
    ])


@router.post("/sessions/{session_id}/scores")
async def add_score(
    session_id: int,
    body: ScoreCreate,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    sc = await de_repo.add_score(
        db, session_id,
        respondent_name=body.respondent_name,
        respondent_role=body.respondent_role,
        d7_1=body.d7_1, d7_2=body.d7_2, d7_3=body.d7_3, d7_4=body.d7_4, d7_5=body.d7_5,
    )
    return success_response(data={"id": sc.id})
