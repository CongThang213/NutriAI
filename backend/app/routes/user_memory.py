from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.schemas.user_memory import UserMemoryResponse, UserMemoryCreate, UserMemoryExportResponse
from app.services.user_memory_service import (
    get_user_memory,
    create_or_update_user_memory,
    delete_user_memory,
    export_user_memory,
    import_user_memory,
)
from app.utils.dependencies import get_current_active_user

router = APIRouter(prefix="/chat/memory", tags=["user-memory"])

@router.get("/", response_model=UserMemoryResponse)
def read_user_memory(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    memory = get_user_memory(db, current_user.user_id)
    if not memory:
        raise HTTPException(status_code=404, detail="No user memory found")
    return memory

@router.post("/", response_model=UserMemoryResponse)
def create_update_user_memory(
    data: UserMemoryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    memory = create_or_update_user_memory(
        db,
        current_user.user_id,
        data.knowledge,
        data.notes,
    )
    return memory


@router.put("/", response_model=UserMemoryResponse)
def update_user_memory(
    data: UserMemoryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return create_or_update_user_memory(
        db,
        current_user.user_id,
        data.knowledge,
        data.notes,
    )

@router.delete("/", summary="Xoá bộ nhớ cá nhân")
def delete_memory(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    ok = delete_user_memory(db, current_user.user_id)
    if not ok:
        raise HTTPException(status_code=404, detail="No user memory found")
    return {"success": True}


@router.get("/export", response_model=UserMemoryExportResponse)
def export_memory(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    exported = export_user_memory(db, current_user.user_id)
    if not exported:
        raise HTTPException(status_code=404, detail="No user memory found")
    return exported


@router.post("/import", response_model=UserMemoryResponse)
def import_memory(
    data: UserMemoryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return import_user_memory(db, current_user.user_id, data.knowledge, data.notes)
