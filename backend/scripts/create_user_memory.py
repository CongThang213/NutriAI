import sys
import os

# Đảm bảo Python nhận diện được thư mục gốc của project
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import engine
# Đảm bảo bạn import đúng tên file/class model UserMemory của bạn
from app.models.user_memory import UserMemory 

def create_table():
    print("Đang khởi tạo bảng user_memory...")
    # Lệnh này sẽ kiểm tra xem bảng có chưa, chưa có thì tạo mới, không đụng tới các bảng khác
    UserMemory.__table__.create(bind=engine, checkfirst=True)
    print("✅ Đã tạo bảng user_memory thành công!")

if __name__ == "__main__":
    create_table()