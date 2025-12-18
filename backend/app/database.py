from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# URL này khớp với hình ảnh alembic.ini bạn đã cấu hình
SQLALCHEMY_DATABASE_URL = "postgresql://nutriai_user:nutriai_pass_dev@postgres:5432/nutriai_db"

engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()