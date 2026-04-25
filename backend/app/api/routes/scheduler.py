from fastapi import APIRouter

from app.schemas.scheduler import SchedulerRunResult, SchedulerState
from app.services.scheduler import local_scheduler


router = APIRouter(prefix="/scheduler", tags=["scheduler"])


@router.post("/run-once", response_model=SchedulerRunResult)
def run_scheduler_once():
    return local_scheduler.run_once()


@router.post("/start", response_model=SchedulerState)
def start_scheduler():
    return local_scheduler.start()


@router.post("/stop", response_model=SchedulerState)
def stop_scheduler():
    return local_scheduler.stop()


@router.get("/status", response_model=SchedulerState)
def get_scheduler_status():
    return local_scheduler.state()
