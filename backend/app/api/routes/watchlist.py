from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from app.api.deps import get_current_user_id
from app.schemas.watchlist import (
    WatchlistCreate,
    WatchlistResponse,
    WatchlistUpdate,
)
from app.services.watchlist_store import (
    WatchlistConflictError,
    watchlist_store,
)


router = APIRouter(prefix="/watchlist", tags=["watchlist"])


@router.post(
    "",
    response_model=WatchlistResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_watchlist_item(
    payload: WatchlistCreate,
    user_id: Annotated[UUID, Depends(get_current_user_id)],
):
    try:
        return watchlist_store.create(user_id, payload)
    except WatchlistConflictError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc


@router.get("", response_model=list[WatchlistResponse])
def list_watchlist_items(
    user_id: Annotated[UUID, Depends(get_current_user_id)],
    is_active: Annotated[bool | None, Query()] = None,
):
    return watchlist_store.list(user_id, is_active=is_active)


@router.get("/{watchlist_id}", response_model=WatchlistResponse)
def get_watchlist_item(
    watchlist_id: UUID,
    user_id: Annotated[UUID, Depends(get_current_user_id)],
):
    record = watchlist_store.get(user_id, watchlist_id)
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="watchlist item not found",
        )
    return record


@router.patch("/{watchlist_id}", response_model=WatchlistResponse)
def update_watchlist_item(
    watchlist_id: UUID,
    payload: WatchlistUpdate,
    user_id: Annotated[UUID, Depends(get_current_user_id)],
):
    try:
        record = watchlist_store.update(user_id, watchlist_id, payload)
    except WatchlistConflictError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc

    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="watchlist item not found",
        )
    return record


@router.post("/{watchlist_id}/pause", response_model=WatchlistResponse)
def pause_watchlist_item(
    watchlist_id: UUID,
    user_id: Annotated[UUID, Depends(get_current_user_id)],
):
    record = watchlist_store.set_active(user_id, watchlist_id, False)
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="watchlist item not found",
        )
    return record


@router.post("/{watchlist_id}/resume", response_model=WatchlistResponse)
def resume_watchlist_item(
    watchlist_id: UUID,
    user_id: Annotated[UUID, Depends(get_current_user_id)],
):
    record = watchlist_store.set_active(user_id, watchlist_id, True)
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="watchlist item not found",
        )
    return record


@router.delete("/{watchlist_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_watchlist_item(
    watchlist_id: UUID,
    user_id: Annotated[UUID, Depends(get_current_user_id)],
):
    deleted = watchlist_store.delete(user_id, watchlist_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="watchlist item not found",
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
