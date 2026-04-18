import json
import hashlib
from pathlib import Path
from datetime import datetime
import streamlit as st

USERS_FILE = Path(__file__).parent.parent / "data" / "users.json"

def _load_users() -> dict:
    if USERS_FILE.exists():
        try:
            with open(USERS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, ValueError):
            return {}
    return {}

def _save_users(users: dict):
    USERS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=2)

def _hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def register(username: str, password: str, name: str, email: str = "") -> tuple:
    if not username or not password or not name:
        return False, "모든 항목을 입력해주세요."
    if len(password) < 4:
        return False, "비밀번호는 4자 이상이어야 합니다."
    users = _load_users()
    if username in users:
        return False, "이미 존재하는 아이디입니다."
    users[username] = {
        "name": name,
        "email": email,
        "password": _hash_password(password),
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "diagnosis_history": [],
        "chat_history": [],
        "is_admin": False
    }
    _save_users(users)
    return True, "회원가입이 완료되었습니다!"

def login(username: str, password: str) -> tuple:
    users = _load_users()
    if username not in users:
        return False, "존재하지 않는 아이디입니다."
    if users[username]["password"] != _hash_password(password):
        return False, "비밀번호가 올바르지 않습니다."
    st.session_state["logged_in"] = True
    st.session_state["username"] = username
    st.session_state["user_name"] = users[username]["name"]
    st.session_state["user_email"] = users[username].get("email", "")
    return True, f"{users[username]['name']}님, 환영합니다!"

def logout():
    keys_to_remove = [k for k in st.session_state.keys()]
    for key in keys_to_remove:
        del st.session_state[key]

def is_logged_in() -> bool:
    return st.session_state.get("logged_in", False)

def get_current_user() -> dict:
    if not is_logged_in():
        return None
    username = st.session_state.get("username")
    users = _load_users()
    if username in users:
        return {"username": username, **users[username]}
    return None

def get_all_users() -> dict:
    return _load_users()

def save_diagnosis_result(username: str, result: dict):
    users = _load_users()
    if username in users:
        if "diagnosis_history" not in users[username]:
            users[username]["diagnosis_history"] = []
        users[username]["diagnosis_history"].append(result)
        _save_users(users)

def save_chat_record(username: str, mentor_name: str, mentor_type: str, messages: list):
    users = _load_users()
    if username in users:
        if "chat_history" not in users[username]:
            users[username]["chat_history"] = []
        users[username]["chat_history"].append({
            "mentor_name": mentor_name,
            "mentor_type": mentor_type,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "message_count": len(messages),
            "messages": messages
        })
        _save_users(users)
