from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Dict, Any
from datetime import datetime

class UserMemoryBase(BaseModel):
    knowledge: Optional[Dict[str, Any]] = Field(None, description="Kiến thức, sở thích, thực đơn cá nhân dạng JSON")
    notes: Optional[str] = Field(None, description="Ghi chú tự do")

class UserMemoryCreate(UserMemoryBase):
    pass

class UserMemoryUpdate(UserMemoryBase):
    pass

class UserMemoryResponse(UserMemoryBase):
    id: int
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UserMemoryExportResponse(UserMemoryBase):
    exported_at: datetime
