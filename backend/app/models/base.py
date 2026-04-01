"""
Base Models và Mixins

Mixins = Reusable pieces of code
- TimestampMixin: Tự động thêm created_at, updated_at
- UUIDMixin: Tự động tạo UUID primary key
"""

from sqlalchemy import Column, DateTime, func, Boolean
from sqlalchemy.dialects.postgresql import UUID
import uuid
from datetime import datetime, timezone


# ==========================================
# MIXIN 1: Timestamp Fields
# ==========================================
class TimestampMixin:
    """
    Mixin thêm created_at và updated_at cho models
    
    Usage:
        class User(Base, TimestampMixin):
            ...
    
    Kết quả: User sẽ có sẵn 2 fields:
    - created_at: Tự động set khi INSERT
    - updated_at: Tự động update khi UPDATE
    """
    
    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),  # PostgreSQL function NOW()
        comment="Record creation timestamp"
    )
    
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),  # Tự động update khi record thay đổi
        comment="Record last update timestamp"
    )


# # ==========================================
# # MIXIN 2: UUID Primary Key
# # ==========================================
# class UUIDMixin:
#     """
#     Mixin thêm UUID primary key
    
#     UUID advantages:
#     - Globally unique (không trùng giữa các servers)
#     - Không sequential (security)
#     - Better cho distributed systems
    
#     Usage:
#         class User(Base, UUIDMixin):
#             ...
    
#     Kết quả: User sẽ có user_id là UUID primary key
#     """
    
#     # Note: Column name sẽ được override ở mỗi model
#     # Ví dụ: User → user_id, Food → food_id
#     id = Column(
#         UUID(as_uuid=True),
#         primary_key=True,
#         default=uuid.uuid4,
#         comment="Unique identifier"
#     )


# ==========================================
# MIXIN 3: Soft Delete
# ==========================================
class SoftDeleteMixin:
    """
    Mixin cho soft delete (xóa mềm)
    """
    is_deleted = Column(
        Boolean, 
        default=False, 
        server_default="false",
        nullable=False, 
        index=True,
        comment="Trạng thái xóa (False=Active, True=Deleted)"
    )
    
    deleted_at = Column(
        DateTime(timezone=True),
        nullable=True,
        default=None,
        comment="Soft delete timestamp"
    )
        
    def soft_delete(self):
        """Đánh dấu xóa mềm với timezone chuẩn"""
        self.is_deleted = True
        self.deleted_at = datetime.now(timezone.utc)
    
    def restore(self):
        """Khôi phục bản ghi"""
        self.is_deleted = False
        self.deleted_at = None


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def generate_uuid() -> uuid.UUID:
    """Generate a new UUID v4"""
    return uuid.uuid4()


# ==========================================
# BASE QUERY METHODS (Optional - Advanced)
# ==========================================

class BaseModelMethods:
    """
    Common query methods for models
    Có thể skip phần này nếu bạn thấy phức tạp
    """
    
    @classmethod
    def get_by_id(cls, db, id):
        """Get record by ID"""
        return db.query(cls).filter(cls.id == id).first()
    
    @classmethod
    def get_all(cls, db, skip=0, limit=100):
        """Get all records with pagination"""
        return db.query(cls).offset(skip).limit(limit).all()
    
    def save(self, db):
        """Save current instance"""
        db.add(self)
        db.commit()
        db.refresh(self)
        return self
    
    def delete(self, db):
        """Delete current instance"""
        db.delete(self)
        db.commit()