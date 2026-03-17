from datetime import datetime
from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional
from pycore.api import success_response

from src.db.session import get_db
from src.db.models import (
    User, AgentTask, AgentLog, EntityType, DataSource,
    IndustryProfile, AiDatasourceAssessment,
)
from src.api.deps import get_current_user

router = APIRouter(prefix="/api/v1/agents", tags=["Agent 采集"])


class TaskCreate(BaseModel):
    name: str
    agent_type: str = "爬虫"
    entity_type_id: Optional[int] = None
    datasource_id: Optional[int] = None
    frequency: str = "日更"
    trigger_mode: str = "手动"


class AiAssessRequest(BaseModel):
    source_url: str = ""
    source_description: str = ""


async def _get_default_profile_id(db: AsyncSession) -> int:
    result = await db.execute(select(IndustryProfile.id).where(IndustryProfile.is_default == True))
    return result.scalar_one()


def _serialize_task(t, entity_name: str = "", ds_name: str = "") -> dict:
    return {
        "id": t.id,
        "name": t.name,
        "entityTypeName": entity_name,
        "attribute": "",
        "datasourceName": ds_name,
        "agentType": t.agent_type,
        "frequency": t.frequency,
        "triggerMode": t.trigger_mode,
        "status": t.status,
        "lastRunAt": t.last_run_at.isoformat().replace("T", " ")[:16] if t.last_run_at else None,
        "lastStatus": t.last_status,
    }


@router.get("/tasks")
async def list_tasks(
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    profile_id = await _get_default_profile_id(db)
    stmt = (
        select(AgentTask, EntityType.name.label("et_name"), DataSource.name.label("ds_name"))
        .outerjoin(EntityType, EntityType.id == AgentTask.entity_type_id)
        .outerjoin(DataSource, DataSource.id == AgentTask.datasource_id)
        .where(AgentTask.industry_profile_id == profile_id)
        .order_by(AgentTask.id)
    )
    result = await db.execute(stmt)
    rows = result.all()
    return success_response(data=[_serialize_task(r[0], r[1] or "", r[2] or "") for r in rows])


@router.post("/tasks")
async def create_task(
    body: TaskCreate,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    profile_id = await _get_default_profile_id(db)
    t = AgentTask(
        name=body.name, agent_type=body.agent_type,
        entity_type_id=body.entity_type_id, datasource_id=body.datasource_id,
        frequency=body.frequency, trigger_mode=body.trigger_mode,
        industry_profile_id=profile_id,
    )
    db.add(t)
    await db.flush()
    return success_response(data=_serialize_task(t))


@router.post("/tasks/{task_id}/run")
async def run_task(
    task_id: int,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    result = await db.execute(select(AgentTask).where(AgentTask.id == task_id))
    task = result.scalar_one_or_none()
    if not task:
        return JSONResponse(status_code=404, content={"success": False, "error": "任务不存在"})

    # MVP: Mock 执行
    task.last_run_at = datetime.utcnow()
    task.last_status = "成功"

    log = AgentLog(
        task_id=task.id,
        status="成功",
        raw_result={"mock": True, "records": 142000},
        records_collected=142000,
        duration_ms=11200,
    )
    db.add(log)
    await db.flush()

    return success_response(data={"taskId": task.id, "status": "成功", "message": "Mock 执行完成"})


@router.get("/tasks/{task_id}/logs")
async def get_logs(
    task_id: int,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(AgentLog)
        .where(AgentLog.task_id == task_id)
        .order_by(AgentLog.run_at.desc())
        .limit(20)
    )
    logs = result.scalars().all()
    return success_response(data=[
        {
            "id": l.id,
            "runAt": l.run_at.isoformat() if l.run_at else "",
            "status": l.status,
            "recordsCollected": l.records_collected,
            "durationMs": l.duration_ms,
            "errorMessage": l.error_message,
        }
        for l in logs
    ])


@router.post("/ai-assess")
async def ai_assess(
    body: AiAssessRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """AI 评估新数据源 — MVP Mock 返回"""
    assessment = AiDatasourceAssessment(
        source_url=body.source_url,
        source_description=body.source_description,
        status="completed",
        suggested_name="AviationStack API" if "aviation" in body.source_url.lower() else "新数据源",
        covered_entity_types=["飞机", "机场"],
        covered_indicator_codes=["D1-1-1", "D1-1-2", "D1-1-3"],
        expected_value_range="10,000 - 500,000",
        commercial_cost="免费",
        technical_difficulty="低",
        estimated_index_boost=3.5,
        recommended_priority="高",
        recommended_reason="该数据源覆盖多个核心指标，接入成本低，预计可提升综合指数约 3.5 分",
        update_frequency="实时",
        quality_rating=4,
        assessed_by=user.id,
        assessed_at=datetime.utcnow(),
    )
    db.add(assessment)
    await db.flush()

    return success_response(data={
        "id": assessment.id,
        "suggestedName": assessment.suggested_name,
        "coveredEntityTypes": assessment.covered_entity_types,
        "coveredIndicatorCodes": assessment.covered_indicator_codes,
        "expectedValueRange": assessment.expected_value_range,
        "commercialCost": assessment.commercial_cost,
        "technicalDifficulty": assessment.technical_difficulty,
        "estimatedIndexBoost": assessment.estimated_index_boost,
        "recommendedPriority": assessment.recommended_priority,
        "recommendedReason": assessment.recommended_reason,
        "updateFrequency": assessment.update_frequency,
        "qualityRating": assessment.quality_rating,
    })
