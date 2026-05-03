import sys
import os

# Đảm bảo Python nhận diện được thư mục gốc của project
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import engine
# Đảm bảo import đúng đường dẫn đến model ChatHistory của bạn
from app.models.chat_history import ChatHistory 

def create_table():
    print("Đang khởi tạo bảng chat_histories...")
    # Lệnh này sẽ tạo bảng nếu nó chưa tồn tại, an toàn cho data cũ
    ChatHistory.__table__.create(bind=engine, checkfirst=True)
    print("✅ Đã tạo bảng chat_histories thành công!")

if __name__ == "__main__":
    create_table()