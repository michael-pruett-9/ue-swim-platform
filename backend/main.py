from typing import Annotated, Literal
from pathlib import Path
import sqlite3

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field, model_validator

from conflict_detection import find_conflicts
from database import DEFAULT_DATABASE_PATH, get_all_swimmers, update_swimmer_status
from practice_ranking import rank_practice_windows, recommend_practice_windows


Weekday = Literal["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
TimeString = Annotated[str, Field(pattern=r"^(?:[01][0-9]|2[0-3]):[0-5][0-9]$")]


class ClassSchedule(BaseModel):
    day: Weekday
    startTime: TimeString
    endTime: TimeString
    label: str | None = None

    @model_validator(mode="after")
    def check_interval(self):
        if self.startTime >= self.endTime:
            raise ValueError("Class startTime must be before endTime on the same day.")
        return self


class SwimmerSchedule(BaseModel):
    id: str
    name: str
    classes: list[ClassSchedule]


class ConflictRequest(BaseModel):
    swimmers: list[SwimmerSchedule]
    day: Weekday
    practiceStartTime: TimeString
    practiceEndTime: TimeString
    transitionMinutes: int = Field(default=0, ge=0, strict=True)

    @model_validator(mode="after")
    def check_unique_swimmers(self):
        ids = [swimmer.id for swimmer in self.swimmers]
        if len(ids) != len(set(ids)):
            raise ValueError("Swimmer ids must be unique.")
        return self

class CandidateWindow(BaseModel):
    startTime: TimeString
    endTime: TimeString


class RankingRequest(BaseModel):
    swimmers: list[SwimmerSchedule]
    day: Weekday
    candidateWindows: list[CandidateWindow]
    transitionMinutes: int = Field(default=0, ge=0, strict=True)

    @model_validator(mode="after")
    def check_unique_swimmers(self):
        ids = [swimmer.id for swimmer in self.swimmers]
        if len(ids) != len(set(ids)):
            raise ValueError("Swimmer ids must be unique.")
        return self


class RecommendationRequest(BaseModel):
    swimmers: list[SwimmerSchedule]
    day: Weekday
    earliestStartTime: TimeString
    latestEndTime: TimeString
    practiceDurationMinutes: int = Field(strict=True)
    transitionMinutes: int = Field(default=0, ge=0, strict=True)

    @model_validator(mode="after")
    def check_unique_swimmers(self):
        ids = [swimmer.id for swimmer in self.swimmers]
        if len(ids) != len(set(ids)):
            raise ValueError("Swimmer ids must be unique.")
        return self


app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


def get_database_path():
    """Overridable dependency so API tests use temporary databases."""
    return DEFAULT_DATABASE_PATH


class SwimmerIdentity(BaseModel):
    id: str
    name: str
    status: Literal['active', 'historical']


@app.get('/api/swimmers', response_model=list[SwimmerIdentity])
def swimmers(
    database_path: Annotated[Path, Depends(get_database_path)],
    status: Literal['active', 'historical'] | None = None,
):
    try:
        return get_all_swimmers(database_path, status=status)
    except sqlite3.OperationalError as error:
        raise HTTPException(status_code=503, detail='Swimmer database unavailable. Initialize and seed the local database.') from error


class SwimmerStatusUpdate(BaseModel):
    status: Literal['active', 'historical']


@app.patch('/api/swimmers/{swimmer_id}/status', response_model=SwimmerIdentity)
def change_swimmer_status(
    swimmer_id: str,
    request: SwimmerStatusUpdate,
    database_path: Annotated[Path, Depends(get_database_path)],
):
    try:
        swimmer = update_swimmer_status(swimmer_id, request.status, database_path)
    except sqlite3.Error as error:
        raise HTTPException(status_code=503, detail='Unable to update swimmer status. Check the swimmer database and try again.') from error
    if swimmer is None:
        raise HTTPException(status_code=404, detail='Swimmer not found.')
    return swimmer


@app.get("/api/health")
def health():
    return {"status": "ok"}


def active_schedules(swimmers, database_path):
    """Filter supplied schedules using current database status, not client status."""
    try:
        active_ids = {row['id'] for row in get_all_swimmers(database_path, status='active')}
    except sqlite3.Error as error:
        raise HTTPException(status_code=503, detail='Unable to verify active swimmers. Scheduling is unavailable until the swimmer database is accessible.') from error
    return [swimmer.model_dump(exclude_none=True) for swimmer in swimmers if swimmer.id in active_ids]


@app.post("/api/conflicts")
def conflicts(request: ConflictRequest, database_path: Annotated[Path, Depends(get_database_path)]):
    try:
        return find_conflicts(
            active_schedules(request.swimmers, database_path),
            request.day,
            request.practiceStartTime,
            request.practiceEndTime,
            request.transitionMinutes,
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error


@app.post("/api/rank-practice-windows")
def rank_windows(request: RankingRequest, database_path: Annotated[Path, Depends(get_database_path)]):
    try:
        return rank_practice_windows(
            active_schedules(request.swimmers, database_path),
            request.day,
            [window.model_dump() for window in request.candidateWindows],
            request.transitionMinutes,
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error


@app.post("/api/recommend-practice-windows")
def recommend_windows(request: RecommendationRequest, database_path: Annotated[Path, Depends(get_database_path)]):
    try:
        return recommend_practice_windows(
            active_schedules(request.swimmers, database_path),
            request.day,
            request.earliestStartTime,
            request.latestEndTime,
            request.practiceDurationMinutes,
            request.transitionMinutes,
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
