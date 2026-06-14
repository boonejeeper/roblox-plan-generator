"""Session save/load as JSON files in ./sessions/."""

import json
import uuid
from datetime import datetime
from pathlib import Path

SESSIONS_DIR = Path("sessions")
SESSIONS_DIR.mkdir(exist_ok=True)


def new_session_id() -> str:
    return str(uuid.uuid4())[:8]


def session_path(session_id: str) -> Path:
    return SESSIONS_DIR / f"{session_id}.json"


def save_session(session_id: str, data: dict) -> None:
    data["last_updated"] = datetime.now().isoformat()
    session_path(session_id).write_text(json.dumps(data, indent=2))


def load_session(session_id: str) -> dict | None:
    path = session_path(session_id)
    if not path.exists():
        return None
    return json.loads(path.read_text())


def list_sessions() -> list[dict]:
    sessions = []
    for f in sorted(SESSIONS_DIR.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True):
        try:
            data = json.loads(f.read_text())
            sessions.append({
                "id": f.stem,
                "game_name": data.get("collected", {}).get("game_name", "Unnamed game"),
                "last_updated": data.get("last_updated", ""),
                "phase": data.get("phase", "gathering"),
            })
        except Exception:
            continue
    return sessions


def new_session() -> tuple[str, dict]:
    sid = new_session_id()
    data = {
        "session_id": sid,
        "phase": "gathering",
        "current_field_index": 0,
        "collected": {},
        "history": [],
        "created": datetime.now().isoformat(),
    }
    save_session(sid, data)
    return sid, data
