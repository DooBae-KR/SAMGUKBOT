"""한 디스코드 서버 안의 여러 맹(본맹·부맹, 1군·2군…).
본맹(1군)은 디스코드 서버 ID 그대로(지금까지 쌓인 데이터 그대로)이고, 2군부터는 음수 ID를 만들어 모든 표의 guild_id 자리에 쓴다.
그래서 명단·활동·이탈자·톡방·부계정·맹 구성 같은 인사 기록은 맹마다 따로 쌓이고, 디스코드 쪽(채널·역할·간부 확인)은 1군 서버를 쓴다.
맹 목록과 간부별 맡은 맹은 1군 서버 저장소 'units'에 둔다: {"items": [{id, name, server, at}], "staff": {디스코드ID: 맹 ID}}.
간부는 맡은 맹만 관리(edit)하고, 순위가 높은 맹(1군)의 간부는 아래 맹(2군…)을 보기만(view) 할 수 있다. 서버 관리자는 모든 맹을 관리한다."""
import re

MAX_UNITS = 5          # 본맹 포함
RESERVED = ("본맹", "1군")


def norm(d):
    d = dict(d or {})
    items = [dict(x) for x in (d.get("items") or []) if isinstance(x, dict) and isinstance(x.get("id"), int) and x["id"] < 0]
    staff = {str(k): int(v) for k, v in (d.get("staff") or {}).items() if str(k).isdigit() and isinstance(v, int)}
    return {"items": items, "staff": staff}


def ids(d, parent):
    """1군(디스코드 서버 ID)부터 순서대로 맹 ID."""
    return [int(parent)] + [x["id"] for x in norm(d)["items"]]


def rank(d, parent, uid):
    """1군=1, 2군=2 … 모르는 맹이면 None."""
    a = ids(d, parent)
    return a.index(int(uid)) + 1 if int(uid) in a else None


def label(d, parent, uid, first="본맹"):
    if int(uid) == int(parent): return first
    x = next((x for x in norm(d)["items"] if x["id"] == int(uid)), None)
    return x["name"] if x else ""


def mine(d, parent, did):
    """간부가 맡은 맹 ID(지정이 없거나 없어진 맹이면 1군)."""
    v = norm(d)["staff"].get(str(did))
    return v if v is not None and v in ids(d, parent) else int(parent)


def mode(d, parent, gid, did, admin=False):
    """그 간부가 그 맹을 'edit'(관리) / 'view'(보기만) / None(못 봄). 2군이 없으면 예전처럼 항상 관리."""
    if not norm(d)["items"]: return "edit" if int(gid) == int(parent) else None
    if rank(d, parent, gid) is None: return None
    if admin: return "edit"
    m = mine(d, parent, did)
    if m == int(gid): return "edit"
    return "view" if rank(d, parent, m) < rank(d, parent, gid) else None


def clean_name(s):
    s = re.sub(r"\s+", " ", str(s or "")).strip()[:20]
    if not s: raise ValueError("맹 이름을 입력해 주세요.")
    return s


def clean_server(s):
    s = str(s or "").strip()
    if s and not (s.isdigit() and len(s) <= 6): raise ValueError("게임 서버 번호는 숫자로 입력해 주세요.")
    return s


def add(d, parent, name, server, new_id, now=""):
    """2군(또는 그다음 맹)을 더한다. → (새 목록, 새 맹 ID)"""
    d = norm(d); name = clean_name(name); server = clean_server(server)
    if len(d["items"]) + 1 >= MAX_UNITS: raise ValueError(f"부맹은 {MAX_UNITS - 1}개까지 등록할 수 있습니다.")
    if any(x["name"] == name for x in d["items"]) or name in RESERVED: raise ValueError(f"'{name}' 이름의 맹이 이미 있습니다.")
    new_id = int(new_id)
    while new_id >= 0 or new_id in ids(d, parent): new_id = -abs(new_id) - 1
    d["items"].append({"id": new_id, "name": name, "server": server, "at": now})
    return d, new_id


def edit(d, parent, uid, name=None, server=None):
    d = norm(d); x = next((x for x in d["items"] if x["id"] == int(uid)), None)
    if not x: raise ValueError("이름을 바꿀 수 있는 맹은 부맹입니다(본맹 이름은 /동맹등록).")
    if name is not None:
        name = clean_name(name)
        if any(y["name"] == name and y is not x for y in d["items"]) or name in RESERVED: raise ValueError(f"'{name}' 이름의 맹이 이미 있습니다.")
        x["name"] = name
    if server is not None: x["server"] = clean_server(server)
    return d


def remove(d, parent, uid):
    """맹을 목록에서 뺀다(그 맹을 맡은 간부는 1군으로). 기록은 지우지 않는다."""
    d = norm(d)
    if not any(x["id"] == int(uid) for x in d["items"]): raise ValueError("본맹은 뺄 수 없습니다.")
    d["items"] = [x for x in d["items"] if x["id"] != int(uid)]
    d["staff"] = {k: v for k, v in d["staff"].items() if v != int(uid)}
    return d


def set_staff(d, parent, did, uid):
    """간부가 맡을 맹을 정한다. 1군이면 지정을 지운다."""
    d = norm(d); did = str(did).strip()
    if not did.isdigit(): raise ValueError("디스코드 사용자 ID가 올바르지 않습니다.")
    if int(uid) not in ids(d, parent): raise ValueError("없는 맹입니다.")
    if int(uid) == int(parent): d["staff"].pop(did, None)
    else: d["staff"][did] = int(uid)
    return d


def find(d, parent, name):
    """맹 이름(본맹·1군 포함)으로 맹 ID. 없으면 None."""
    name = re.sub(r"\s+", " ", str(name or "")).strip()
    if name in RESERVED: return int(parent)
    return next((x["id"] for x in norm(d)["items"] if x["name"] == name), None)
