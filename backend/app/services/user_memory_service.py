import copy
from sqlalchemy.orm import Session
from uuid import UUID
from datetime import datetime, timezone
from datetime import date as date_type
from zoneinfo import ZoneInfo

from app.models.user_memory import UserMemory


HEALTH_STATUS_VALUES = {"normal", "sick_light", "sick_moderate", "recovery"}
DEFAULT_WATER_TARGET_ML = 2200
DEFAULT_WATER_NUDGE_MAX_DAILY = 3
DEFAULT_USER_TIMEZONE = "Asia/Ho_Chi_Minh"
APP_TZ = ZoneInfo(DEFAULT_USER_TIMEZONE)
WATER_REMINDER_HOURS = {9, 13, 16, 20}
WATER_NUDGE_COUNTER_RETENTION_DAYS = 35

def get_user_memory(db: Session, user_id: UUID):
    return db.query(UserMemory).filter(UserMemory.user_id == user_id).first()


def ensure_user_memory(db: Session, user_id: UUID) -> UserMemory:
    memory = get_user_memory(db, user_id)
    if memory:
        return memory

    memory = UserMemory(user_id=user_id, knowledge={}, notes=None)
    db.add(memory)
    db.commit()
    db.refresh(memory)
    return memory

def create_or_update_user_memory(db: Session, user_id: UUID, knowledge, notes):
    memory = db.query(UserMemory).filter(UserMemory.user_id == user_id).first()
    if memory:
        memory.knowledge = knowledge
        memory.notes = notes
    else:
        memory = UserMemory(user_id=user_id, knowledge=knowledge, notes=notes)
        db.add(memory)
    db.commit()
    db.refresh(memory)
    return memory

def delete_user_memory(db: Session, user_id: UUID):
    memory = db.query(UserMemory).filter(UserMemory.user_id == user_id).first()
    if memory:
        db.delete(memory)
        db.commit()
        return True
    return False


def export_user_memory(db: Session, user_id: UUID):
    memory = get_user_memory(db, user_id)
    if not memory:
        return None

    return {
        "knowledge": memory.knowledge,
        "notes": memory.notes,
        "exported_at": datetime.now(timezone.utc),
    }


def import_user_memory(db: Session, user_id: UUID, knowledge, notes):
    return create_or_update_user_memory(db, user_id, knowledge, notes)


def _normalize_knowledge(memory: UserMemory) -> dict:
    # deepcopy: gán lại cùng một dict đã sửa tại chỗ thì SQLAlchemy không phát hiện thay đổi (JSON không tự theo dõi)
    data = copy.deepcopy(memory.knowledge) if isinstance(memory.knowledge, dict) else {}
    if "water_tracking" not in data or not isinstance(data.get("water_tracking"), dict):
        data["water_tracking"] = {
            "daily_target_ml": DEFAULT_WATER_TARGET_ML,
            "logs_by_date": {},
        }
    if "health_status" not in data:
        data["health_status"] = "normal"
    water_nudge = data.get("water_nudge") if isinstance(data.get("water_nudge"), dict) else {}
    if "enabled" not in water_nudge:
        water_nudge["enabled"] = True
    if not water_nudge.get("timezone"):
        water_nudge["timezone"] = DEFAULT_USER_TIMEZONE
    if not isinstance(water_nudge.get("max_daily"), int):
        water_nudge["max_daily"] = DEFAULT_WATER_NUDGE_MAX_DAILY
    if not isinstance(water_nudge.get("sent_by_date"), dict):
        water_nudge["sent_by_date"] = {}
    data["water_nudge"] = water_nudge
    return data


def _resolve_timezone_name(tz_name: str | None) -> str:
    candidate = (tz_name or DEFAULT_USER_TIMEZONE).strip() or DEFAULT_USER_TIMEZONE
    try:
        ZoneInfo(candidate)
        return candidate
    except Exception:
        return "UTC"


def _validate_timezone_name(tz_name: str) -> str:
    candidate = (tz_name or "").strip()
    if not candidate:
        raise ValueError("timezone cannot be empty")
    try:
        ZoneInfo(candidate)
        return candidate
    except Exception as exc:
        raise ValueError("Invalid timezone") from exc


def _prune_old_nudge_counters(
    sent_by_date: dict,
    timezone_name: str,
    now_utc: datetime | None = None,
) -> dict:
    if not isinstance(sent_by_date, dict):
        return {}

    utc_now = now_utc or datetime.now(timezone.utc)
    tz = ZoneInfo(_resolve_timezone_name(timezone_name))
    local_today = utc_now.astimezone(tz).date()
    cutoff = local_today.toordinal() - WATER_NUDGE_COUNTER_RETENTION_DAYS

    pruned: dict[str, int] = {}
    for key, value in sent_by_date.items():
        try:
            day = date_type.fromisoformat(str(key))
        except Exception:
            continue
        if day.toordinal() >= cutoff:
            pruned[str(key)] = int(value or 0)
    return pruned


def get_water_nudge_config(db: Session, user_id: UUID) -> dict:
    memory = ensure_user_memory(db, user_id)
    knowledge = _normalize_knowledge(memory)
    nudge = knowledge.get("water_nudge") or {}
    timezone_name = _resolve_timezone_name(str(nudge.get("timezone") or DEFAULT_USER_TIMEZONE))

    sent_by_date = _prune_old_nudge_counters(
        nudge.get("sent_by_date") or {},
        timezone_name=timezone_name,
    )

    return {
        "enabled": bool(nudge.get("enabled", True)),
        "timezone": timezone_name,
        "max_daily": int(nudge.get("max_daily") or DEFAULT_WATER_NUDGE_MAX_DAILY),
        "sent_by_date": sent_by_date,
    }


def update_water_nudge_settings(
    db: Session,
    user_id: UUID,
    enabled: bool | None = None,
    timezone_name: str | None = None,
    max_daily: int | None = None,
) -> dict:
    memory = ensure_user_memory(db, user_id)
    knowledge = _normalize_knowledge(memory)
    nudge = knowledge.get("water_nudge") or {}

    if enabled is not None:
        nudge["enabled"] = bool(enabled)
    if timezone_name is not None:
        nudge["timezone"] = _validate_timezone_name(timezone_name)
    if max_daily is not None:
        if max_daily < 1 or max_daily > 10:
            raise ValueError("max_daily must be between 1 and 10")
        nudge["max_daily"] = int(max_daily)

    resolved_timezone = _resolve_timezone_name(str(nudge.get("timezone") or DEFAULT_USER_TIMEZONE))
    nudge["timezone"] = resolved_timezone
    nudge["sent_by_date"] = _prune_old_nudge_counters(
        nudge.get("sent_by_date") or {},
        timezone_name=resolved_timezone,
    )

    knowledge["water_nudge"] = nudge
    memory.knowledge = knowledge
    db.commit()
    db.refresh(memory)
    return get_water_nudge_config(db, user_id)


def _is_water_reminder_window(timezone_name: str, now_utc: datetime | None = None) -> tuple[bool, str]:
    utc_now = now_utc or datetime.now(timezone.utc)
    tz = ZoneInfo(_resolve_timezone_name(timezone_name))
    local_now = utc_now.astimezone(tz)
    return local_now.hour in WATER_REMINDER_HOURS, local_now.date().isoformat()


def can_send_water_nudge_now(
    db: Session,
    user_id: UUID,
    health_status: str,
    water_summary: dict,
    now_utc: datetime | None = None,
    require_time_window: bool = True,
) -> bool:
    nudge_cfg = get_water_nudge_config(db, user_id)
    if not nudge_cfg["enabled"]:
        return False

    in_window, local_date_key = _is_water_reminder_window(nudge_cfg["timezone"], now_utc=now_utc)
    if require_time_window and not in_window:
        return False

    completion_percent = float(water_summary.get("completion_percent") or 0)
    remaining_ml = int(water_summary.get("remaining_ml") or 0)
    need_nudge = (
        completion_percent < 75
        or remaining_ml > 600
        or health_status in {"sick_light", "sick_moderate", "recovery"}
    )
    if not need_nudge:
        return False

    sent_by_date = nudge_cfg["sent_by_date"]
    sent_today = int(sent_by_date.get(local_date_key, 0))
    return sent_today < max(1, int(nudge_cfg["max_daily"]))


def mark_water_nudge_sent(
    db: Session,
    user_id: UUID,
    now_utc: datetime | None = None,
    commit: bool = True,
) -> int:
    memory = ensure_user_memory(db, user_id)
    knowledge = _normalize_knowledge(memory)
    nudge = knowledge.get("water_nudge") or {}
    timezone_name = _resolve_timezone_name(str(nudge.get("timezone") or DEFAULT_USER_TIMEZONE))
    _, local_date_key = _is_water_reminder_window(timezone_name, now_utc=now_utc)

    sent_by_date = _prune_old_nudge_counters(
        nudge.get("sent_by_date") or {},
        timezone_name=timezone_name,
        now_utc=now_utc,
    )
    sent_by_date[local_date_key] = int(sent_by_date.get(local_date_key, 0)) + 1
    nudge["sent_by_date"] = sent_by_date
    knowledge["water_nudge"] = nudge
    memory.knowledge = knowledge

    if commit:
        db.commit()
        db.refresh(memory)
    else:
        db.flush()
    return int(sent_by_date[local_date_key])


def build_water_nudge_message(health_status: str, water_summary: dict) -> str:
    remaining_ml = int(water_summary.get("remaining_ml") or 0)

    if health_status == "sick_moderate":
        return "Nhac nhe: ban thu bo sung 150-200ml nuoc am nhe, uong tung ngum nho se de chiu hon do."
    if health_status in {"sick_light", "recovery"}:
        return "Nhac vui: bo sung them 200ml nuoc am nha, co the se giup co the phuc hoi nhanh hon do."
    if remaining_ml > 800:
        return "Nhac vui: hom nay ban con thieu kha nhieu nuoc, thu uong them 200ml ngay bay gio nhe."
    return "Nhac nhe: dung quen bo sung them mot it nuoc nua nha."


def get_health_status(db: Session, user_id: UUID) -> str:
    memory = get_user_memory(db, user_id)
    if not memory or not isinstance(memory.knowledge, dict):
        return "normal"

    status = str(memory.knowledge.get("health_status") or "normal")
    if status not in HEALTH_STATUS_VALUES:
        return "normal"
    return status


def set_user_health_status(db: Session, user_id: UUID, health_status: str) -> str:
    if health_status not in HEALTH_STATUS_VALUES:
        raise ValueError("Invalid health_status")

    memory = ensure_user_memory(db, user_id)
    knowledge = _normalize_knowledge(memory)
    knowledge["health_status"] = health_status
    memory.knowledge = knowledge
    db.commit()
    db.refresh(memory)
    return health_status


def get_health_meal_suggestions(db: Session, user_id: UUID) -> dict:
    status = get_health_status(db, user_id)

    mapping = {
        "normal": {
            "priority": "goal",
            "scenarios": [
                {
                    "situation": "Ăn uống bình thường, muốn giữ nhịp dinh dưỡng",
                    "meals": [
                        "Cơm gạo lứt + ức gà áp chảo",
                        "Salad cá ngừ bơ trứng",
                        "Canh rau củ + đậu hũ non",
                    ],
                    "notes": [
                        "Giữ cân bằng protein, rau và tinh bột tốt",
                        "Phù hợp cho ngày làm việc hoặc tập luyện nhẹ",
                    ],
                },
                {
                    "situation": "Muốn ăn gọn, ít thời gian chuẩn bị",
                    "meals": [
                        "Yến mạch sữa chua + chuối",
                        "Bánh mì nguyên cám + trứng luộc",
                        "Bún gạo lứt trộn rau + ức gà xé",
                    ],
                    "notes": [
                        "Ưu tiên món nhanh, đủ đạm và chất xơ",
                        "Giữ lượng dầu mỡ thấp",
                    ],
                },
            ],
        },
        "sick_light": {
            "priority": "recovery",
            "scenarios": [
                {
                    "situation": "Cảm cúm nhẹ, nghẹt mũi, mệt nhẹ",
                    "meals": [
                        "Cháo gà xé",
                        "Súp bí đỏ",
                        "Cá hấp gừng",
                        "Trứng hấp mềm",
                    ],
                    "notes": [
                        "Ưu tiên món ấm, dễ tiêu",
                        "Chia nhỏ bữa và uống nước ấm từng ngụm",
                    ],
                },
                {
                    "situation": "Đau họng, khó nuốt, cần món mềm",
                    "meals": [
                        "Cháo yến mạch thịt bằm",
                        "Súp gà rau củ xay",
                        "Nui nấu mềm với đậu hũ",
                        "Khoai lang nghiền",
                    ],
                    "notes": [
                        "Tránh món quá nóng, quá cay hoặc quá khô",
                        "Ưu tiên kết cấu mềm, dễ nuốt",
                    ],
                },
                {
                    "situation": "Mệt nhẹ, ăn ít, cần nạp năng lượng dịu",
                    "meals": [
                        "Phở gà nước trong",
                        "Cháo thịt bằm cà rốt",
                        "Sữa chua không đường + chuối chín",
                        "Canh rau củ hầm mềm",
                    ],
                    "notes": [
                        "Ăn ít nhưng đều trong ngày",
                        "Kết hợp nước ấm hoặc nước canh để bù nước",
                    ],
                },
            ],
        },
        "sick_moderate": {
            "priority": "recovery",
            "scenarios": [
                {
                    "situation": "Đau bụng nhẹ, dạ dày nhạy cảm",
                    "meals": [
                        "Cháo trắng thịt nạc",
                        "Cơm mềm + cá hấp",
                        "Súp khoai tây cà rốt",
                        "Bánh mì nướng mềm + trứng luộc",
                    ],
                    "notes": [
                        "Giữ món ít dầu mỡ, ít gia vị",
                        "Ăn từng phần nhỏ để dạ dày dễ chịu hơn",
                    ],
                },
                {
                    "situation": "Buồn nôn, ăn kém, cần món rất nhẹ",
                    "meals": [
                        "Cháo loãng gà xé",
                        "Súp bí đỏ xay mịn",
                        "Khoai tây nghiền",
                        "Bún nước trong ít dầu",
                    ],
                    "notes": [
                        "Ưu tiên thức ăn ấm, không quá béo",
                        "Chia nhiều bữa nhỏ thay vì ăn một lần nhiều",
                    ],
                },
                {
                    "situation": "Mệt nhiều, cần phục hồi sau sốt hoặc sau ốm",
                    "meals": [
                        "Cháo thịt bằm cà rốt",
                        "Súp gà rau củ",
                        "Trứng hấp",
                        "Nui nấu mềm với thịt nạc",
                    ],
                    "notes": [
                        "Ăn được trước rồi mới tăng dần khẩu phần",
                        "Theo dõi nước uống và nghỉ ngơi nhiều hơn",
                    ],
                },
            ],
        },
        "recovery": {
            "priority": "recovery",
            "scenarios": [
                {
                    "situation": "Đang hồi phục sau cảm cúm, muốn quay lại ăn đều",
                    "meals": [
                        "Nui nấu mềm với thịt nạc",
                        "Phở bò nạc ít béo",
                        "Canh khoai tây hầm mềm",
                        "Đậu hũ non sốt nấm",
                    ],
                    "notes": [
                        "Tăng dần đạm và tinh bột để lấy lại sức",
                        "Vẫn giữ món dễ tiêu trong 1-2 ngày đầu",
                    ],
                },
                {
                    "situation": "Phục hồi sau đau bụng hoặc rối loạn tiêu hóa",
                    "meals": [
                        "Khoai lang hấp + đậu hũ",
                        "Cháo yến mạch thịt nạc",
                        "Canh bí đỏ nấu mềm",
                        "Cơm mềm + cá hấp gừng",
                    ],
                    "notes": [
                        "Quay lại món đặc hơn từ từ",
                        "Theo dõi phản ứng tiêu hóa trước khi tăng khẩu phần",
                    ],
                },
                {
                    "situation": "Đỡ mệt, cần thêm năng lượng để trở lại nhịp thường",
                    "meals": [
                        "Cơm mềm + ức gà xé",
                        "Salad trứng + bơ",
                        "Sữa chua Hy Lạp + trái cây mềm",
                        "Bún gạo lứt rau củ + tôm hấp",
                    ],
                    "notes": [
                        "Bắt đầu tăng chất lượng bữa ăn theo từng bước nhỏ",
                        "Có thể dần quay lại goal bình thường khi cơ thể ổn hơn",
                    ],
                },
            ],
        },
    }

    selected = mapping.get(status, mapping["normal"])
    scenarios = selected.get("scenarios", [])
    meals: list[str] = []
    notes: list[str] = []
    for scenario in scenarios:
        for meal in scenario.get("meals", []):
            if meal not in meals:
                meals.append(meal)
        for note in scenario.get("notes", []):
            if note not in notes:
                notes.append(note)

    return {
        "health_status": status,
        "priority": selected["priority"],
        "meals": meals,
        "notes": notes,
        "scenarios": scenarios,
    }


def _water_status_from_percent(completion_percent: float) -> str:
    if completion_percent < 40:
        return "low"
    if completion_percent < 75:
        return "medium"
    if completion_percent <= 100:
        return "good"
    return "excellent"


def get_water_summary(db: Session, user_id: UUID, summary_date: date_type | None = None) -> dict:
    current_date = summary_date or datetime.now(APP_TZ).date()
    date_key = current_date.isoformat()

    memory = ensure_user_memory(db, user_id)
    knowledge = _normalize_knowledge(memory)
    water_tracking = knowledge["water_tracking"]
    logs_by_date = water_tracking.get("logs_by_date") or {}
    day_logs = logs_by_date.get(date_key) or []

    total = int(sum(int(item.get("amount_ml", 0)) for item in day_logs))
    target = int(water_tracking.get("daily_target_ml") or DEFAULT_WATER_TARGET_ML)
    completion = round((total / target) * 100, 1) if target > 0 else 0.0
    remaining = max(target - total, 0)

    return {
        "date": current_date,
        "total_water_ml": total,
        "daily_target_ml": target,
        "completion_percent": completion,
        "remaining_ml": remaining,
        "status": _water_status_from_percent(completion),
        "notes": [
            "Ưu tiên uống nước ấm khi đang mệt",
            "Chia nhỏ mỗi lần 150-250ml",
        ],
    }


def add_water_log(
    db: Session,
    user_id: UUID,
    amount_ml: int,
    logged_at: datetime | None = None,
) -> dict:
    if amount_ml <= 0:
        raise ValueError("amount_ml must be greater than 0")

    log_time = logged_at or datetime.now(timezone.utc)
    if log_time.tzinfo is None:
        log_time = log_time.replace(tzinfo=timezone.utc)

    memory = ensure_user_memory(db, user_id)
    knowledge = _normalize_knowledge(memory)
    water_tracking = knowledge["water_tracking"]
    logs_by_date = water_tracking.get("logs_by_date") or {}

    local_date = log_time.astimezone(APP_TZ).date()
    date_key = local_date.isoformat()
    day_logs = logs_by_date.get(date_key) or []
    day_logs.append(
        {
            "amount_ml": int(amount_ml),
            "logged_at": log_time.isoformat(),
        }
    )
    logs_by_date[date_key] = day_logs
    water_tracking["logs_by_date"] = logs_by_date
    knowledge["water_tracking"] = water_tracking
    memory.knowledge = knowledge

    db.commit()
    db.refresh(memory)

    summary = get_water_summary(db, user_id, summary_date=local_date)
    return {
        "success": True,
        "total_water_ml": summary["total_water_ml"],
        "daily_target_ml": summary["daily_target_ml"],
        "remaining_ml": summary["remaining_ml"],
        "message": "Water log added",
    }
