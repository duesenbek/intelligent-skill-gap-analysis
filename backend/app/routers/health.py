from datetime import datetime, timezone
from typing import Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.config import Settings, get_settings
from app.database import get_db

router = APIRouter(tags=["System"])


class HealthResponse(BaseModel):
    status: Literal["ok", "degraded"]
    database: Literal["connected", "unreachable"]
    version: str
    timestamp: datetime


@router.get("/health", response_model=HealthResponse, operation_id="getHealth")
def get_health(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> HealthResponse:
    try:
        db.execute(text("SELECT 1"))
        db_status: Literal["connected", "unreachable"] = "connected"
        service_status: Literal["ok", "degraded"] = "ok"
    except SQLAlchemyError:
        db_status = "unreachable"
        service_status = "degraded"

    return HealthResponse(
        status=service_status,
        database=db_status,
        version=settings.app_version,
        timestamp=datetime.now(timezone.utc),
    )
