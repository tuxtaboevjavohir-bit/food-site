"""Food house — штаб ИИ-агентов. Запуск: python app.py → http://localhost:8000"""
import json
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")

from fastapi import Body, FastAPI, File, Form, HTTPException, UploadFile  # noqa: E402
import hashlib  # noqa: E402
import hmac  # noqa: E402

from fastapi import Request  # noqa: E402
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse, Response, StreamingResponse  # noqa: E402
from pydantic import BaseModel  # noqa: E402

import agents  # noqa: E402
import memory  # noqa: E402
import paloma  # noqa: E402
import whatsapp  # noqa: E402
from fastapi import BackgroundTasks  # noqa: E402

BASE = Path(__file__).parent
APP_VERSION = "2026-12-26.5"
app = FastAPI(title="Food house — штаб агентов")

# ---------- скорость: сжатие ответов и прогрев данных Paloma ----------
import threading as _th  # noqa: E402
import time as _time  # noqa: E402
from fastapi.middleware.gzip import GZipMiddleware  # noqa: E402

app.add_middleware(GZipMiddleware, minimum_size=800)   # страницы и данные уходят сжатыми — в 3–5 раз меньше
_last_seen = {"t": 0.0}


def _warmer():
    """Пока сайтом пользуются (последние 20 мин), держим «сегодня» и «вчера» свежими в памяти."""
    _time.sleep(3)
    paloma.warm()
    while True:
        _time.sleep(40)
        if _time.time() - _last_seen["t"] < 20 * 60:
            paloma.warm()


@app.on_event("startup")
def _start_warmer():
    _th.Thread(target=_warmer, daemon=True).start()


@app.api_route("/healthz", methods=["GET", "HEAD"])
def healthz():
    """Для пинга (UptimeRobot), чтобы Render не усыплял сайт."""
    return {"ok": True}
memory.init_db()
import inventory  # noqa: E402
inventory.init()
import invoices  # noqa: E402
invoices.init()
import stockroom  # noqa: E402
stockroom.init()
import customers  # noqa: E402
customers.init()
try:
    memory.seed_fixed_once()
except Exception as _e:
    print('seed_fixed_once:', _e)


def _seed_limits():
    """Одноразово: минимумы, нормы и режим закупа из зашифрованного файла, остатки точек на 17:01."""
    key, f = os.getenv("STOCK_SEED_KEY", "").strip(), BASE / "seed.enc"
    if not key or not f.exists() or memory.get_setting("inv_seed_limits", ""):
        return
    import json as _j
    from cryptography.fernet import Fernet
    from invoices import _tx
    d = _j.loads(Fernet(key.encode()).decrypt(f.read_bytes()))
    its, pts, day = {i["name"]: i for i in inventory.items()}, memory.points(), memory.get_setting("inv_import_day", "")
    pts = [next(p for p in pts if p.startswith(x)) for x in ("28", "13", "Озен")]
    now, res = memory._now(), {"limits": 0, "zero": 0, "stock": 0, "skip": []}
    mv = memory._run("SELECT id, item_id, loc, kind FROM inv_moves", fetch="all")
    cards, al = stockroom._cards()
    sold = stockroom._sold(day, day)[0] if day == memory.local_now().date().isoformat() else {}
    need = stockroom._need(sold, cards, al)
    ok = {p for p in pts if p in need and all(m["kind"] == "import" for m in mv if m["loc"] == p)}   # точку уже правили руками, не трогаем
    imp, have = {(m["item_id"], m["loc"]): m["id"] for m in mv if m["kind"] == "import"}, {(m["item_id"], m["loc"]) for m in mv}

    def work(q):
        def ins(iid, loc, x, fact):
            q("INSERT INTO inv_moves(day, item_id, loc, qty, kind, ref, note, fact, created) VALUES (?, ?, ?, ?, 'import', 'imp-seed2', 'остатки из файла', ?, ?)", (day, iid, loc, x, fact, now))
        for name, *cs in d["rows"]:
            it = its.get(name)
            if not it:
                res["skip"].append(name)
                continue
            m = 1 if it["unit"] == "pcs" else 1000
            for p, (lo, norm, left) in zip(pts, cs):
                if (lo or norm) and not q("SELECT 1 AS x FROM inv_limits WHERE item_id = ? AND loc = ?", (it["id"], p)).fetchone():
                    q("INSERT INTO inv_limits(item_id, loc, min_qty, norm) VALUES (?, ?, ?, ?)", (it["id"], p, lo and lo * m, norm and norm * m))
                    res["limits"] += 1
                if left is None or not day:
                    continue
                k, spent = (it["id"], p), need.get(p, {}).get(it["id"], 0)
                if p in ok:
                    if k in imp:
                        q("UPDATE inv_moves SET qty = ?, fact = ?, created = ? WHERE id = ?", (left * m + spent, left * m, now, imp[k]))
                    else:
                        ins(it["id"], p, left * m + spent, left * m)
                    res["stock"] += 1
                elif k not in have and not left:
                    ins(it["id"], p, 0, 0)
                    res["zero"] += 1
        for name in d["wh0"]:
            if day and name in its and (its[name]["id"], inventory.WAREHOUSE) not in have:
                ins(its[name]["id"], inventory.WAREHOUSE, 0, 0)
                res["zero"] += 1
        for name in d["sales"]:
            q("UPDATE inv_items SET buy = 'sales' WHERE name = ?", (name,))
        for name in d["nowa"]:
            q("UPDATE inv_items SET wa = 0 WHERE name = ?", (name,))
        for p in ok:
            q("DELETE FROM settings WHERE k = ?", (f"invsale:{p}:{day}",))
        q("INSERT INTO settings(k, v) VALUES ('inv_seed_limits', ?)", (now,))
    with inventory._sync_lock:
        _tx(work)
    print("SEED2 done:", res, "live points:", sorted(ok), flush=True)


try:
    _seed_limits()
except Exception as _e:
    print("SEED2 error:", type(_e).__name__, _e, flush=True)
_mc = memory.memory_context
memory.memory_context = lambda: _mc() + customers.crm_context()   # агенты видят и клиентов

# ---------- вход по паролю ----------
PASSWORD = os.getenv("APP_PASSWORD", "").strip()
TOKEN = hashlib.sha256(("foodhouse:" + PASSWORD).encode()).hexdigest() if PASSWORD else ""
LOGIN_HTML = """<!DOCTYPE html><html lang="ru"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Food house — вход</title><link rel="icon" href="/favicon.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><style>body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;
background:radial-gradient(900px 500px at 20% 0%,#0b3a5c,transparent 60%),radial-gradient(800px 500px at 100% 100%,#4c1d95,transparent 60%),#03060d;color:#e6f1ff;font-family:system-ui,-apple-system,sans-serif}form{background:rgba(12,22,40,.75);backdrop-filter:blur(12px);border:1px solid #1b2b48;box-shadow:0 0 40px #22d3ee22;
border-radius:16px;padding:32px;width:320px;text-align:center}h1{font-size:22px;margin:0 0 6px}h1 span{background:linear-gradient(90deg,#22d3ee,#a855f7);-webkit-background-clip:text;background-clip:text;color:transparent}p{color:#7f93b3;margin:0 0 20px}
input{width:100%;box-sizing:border-box;padding:12px;border-radius:10px;border:1px solid #3a2b21;background:radial-gradient(900px 500px at 20% 0%,#0b3a5c,transparent 60%),radial-gradient(800px 500px at 100% 100%,#4c1d95,transparent 60%),#03060d;color:#e6f1ff;font-size:16px}
button{margin-top:12px;width:100%;padding:12px;border:0;border-radius:10px;background:linear-gradient(135deg,#22d3ee,#a855f7);color:#020617;font-weight:700;font-size:16px;cursor:pointer}
.err{color:#ff8f8f;margin-top:10px}</style></head><body><form method="post" action="/login">
<img src="/logo.png" alt="Food house" style="width:96px;height:96px;border-radius:50%;box-shadow:0 0 30px #22d3ee55;margin-bottom:10px"><h1>Food <span>house</span></h1><p>Штаб агентов</p><input type="password" name="password" placeholder="Пароль" autofocus>
<button>Войти</button>%ERR%</form></body></html>"""


@app.middleware("http")
async def auth(request: Request, call_next):
    if request.url.path.startswith("/api/"):
        _last_seen["t"] = _time.time()
    path = request.url.path
    public = (path in ("/p", "/face", "/m", "/r", "/o", "/login", "/healthz", "/logo.png", "/favicon.png", "/favicon.ico", "/apple-touch-icon.png")
              or path.startswith(("/p/api/", "/face/", "/m/api/", "/o/api/", "/webhook/")))
    if not PASSWORD or public:
        return await call_next(request)
    if hmac.compare_digest(request.cookies.get("fh_auth", ""), TOKEN):
        return await call_next(request)
    if request.url.path.startswith("/api/"):
        return JSONResponse({"detail": "Нужно войти"}, status_code=401)
    return RedirectResponse("/login", status_code=303)


@app.get("/login")
def login_page():
    return HTMLResponse(LOGIN_HTML.replace("%ERR%", ""))


@app.post("/login")
def login(password: str = Form("")):
    if PASSWORD and hmac.compare_digest(password.strip(), PASSWORD):
        resp = RedirectResponse("/", status_code=303)
        resp.set_cookie("fh_auth", TOKEN, max_age=60 * 60 * 24 * 30, httponly=True, samesite="lax")
        return resp
    return HTMLResponse(LOGIN_HTML.replace("%ERR%", '<div class="err">Неверный пароль</div>'), status_code=401)


class TaskIn(BaseModel):
    text: str
    lang: str = "ru"


class ReplyIn(BaseModel):
    phone: str
    text: str


class ToggleIn(BaseModel):
    on: bool


class FactIn(BaseModel):
    text: str


@app.api_route("/", methods=["GET", "HEAD"])
def index():
    return FileResponse(BASE / "index.html")


# ---------- файлы 3D-офиса ----------
STATIC_JS = {"three.module.min.js", "OrbitControls.js", "office3d.js", "qrcode.js"}


@app.get("/stock_ui.js")
def stock_ui_js():
    return FileResponse(BASE / "stock_ui.js", media_type="text/javascript", headers={"Cache-Control": "no-cache"})


@app.get("/stock_ui.css")
def stock_ui_css():
    return FileResponse(BASE / "stock_ui.css", media_type="text/css", headers={"Cache-Control": "no-cache"})


@app.get("/fonts/{name}")
def fonts(name: str):
    if name not in ("golos-latin.woff2", "golos-cyrillic.woff2", "golos-cyrillic-ext.woff2"):
        raise HTTPException(404)
    return FileResponse(BASE / name, media_type="font/woff2", headers={"Cache-Control": "public, max-age=2592000"})


@app.get("/{name}.js")
def js_file(name: str):
    fname = name + ".js"
    if fname not in STATIC_JS:
        raise HTTPException(404)
    return FileResponse(BASE / fname, media_type="text/javascript", headers={"Cache-Control": "public, max-age=604800"})


IMAGES = {"logo.png": "image/png", "apple-touch-icon.png": "image/png", "favicon.png": "image/png", "favicon.ico": "image/x-icon"}


@app.get("/logo.png")
@app.get("/apple-touch-icon.png")
@app.get("/favicon.png")
@app.get("/favicon.ico")
def image_file(request: Request):
    name = request.url.path.lstrip("/")
    return FileResponse(BASE / name, media_type=IMAGES[name], headers={"Cache-Control": "public, max-age=86400"})


@app.get("/api/info")
def info():
    return {
        "version": APP_VERSION,
        "demo": agents.demo_mode(),
        "db": "postgres" if memory.USE_PG else "sqlite",
        "paloma": paloma.connected(),
        "whatsapp": whatsapp.connected(),
        "model": agents.MODEL,
        "agents": {k: {"name": v["name"], "emoji": v["emoji"]} for k, v in agents.AGENTS.items()},
        "missing": _missing_files(),
    }


def _missing_files() -> list[str]:
    """Какие файлы на GitHub старые или не загружены (по наличию нужных функций)."""
    miss = []
    if not all(hasattr(memory, f) for f in ("purchase_day_get", "purchase_report", "supplier_list")):
        miss.append("memory.py")
    if not hasattr(paloma, "revenue"):
        miss.append("paloma.py")
    try:
        import purchases_pdf  # noqa: F401
    except Exception:
        miss.append("purchases_pdf.py / requirements.txt")
    for f in ("DejaVuSans.ttf", "DejaVuSans-Bold.ttf"):
        if not (BASE / f).exists():
            miss.append(f)
    return miss


@app.post("/api/task")
def task(body: TaskIn):
    if not body.text.strip():
        raise HTTPException(400, "Пустая задача")

    def stream():
        try:
            for event in agents.run_task(body.text.strip(), "kk" if body.lang == "kk" else "ru"):
                yield json.dumps(event, ensure_ascii=False) + "\n"
        except Exception as e:  # ошибку показываем на странице
            yield json.dumps({"type": "error", "text": str(e)}, ensure_ascii=False) + "\n"

    return StreamingResponse(stream(), media_type="application/x-ndjson")


@app.get("/api/history")
def history():
    return memory.list_tasks()


@app.get("/api/memory")
def get_memory():
    return memory.list_facts()


@app.post("/api/memory")
def add_memory(body: FactIn):
    if not body.text.strip():
        raise HTTPException(400, "Пустой факт")
    memory.add_fact(body.text)
    return memory.list_facts()


@app.delete("/api/memory/{fact_id}")
def del_memory(fact_id: int):
    memory.delete_fact(fact_id)
    return memory.list_facts()


@app.get("/api/menu")
def get_menu():
    return memory.list_menu()


@app.post("/api/menu/upload")
async def upload_menu(files: list[UploadFile] = File(...), mode: str = Form("replace")):
    images = []
    for f in files:
        data = await f.read()
        is_pdf = (f.content_type == "application/pdf") or data[:5] == b"%PDF-"
        limit = 25 if is_pdf else 5
        if len(data) > limit * 1024 * 1024:
            raise HTTPException(400, f"Файл {f.filename} больше {limit} МБ")
        images.append((data, "application/pdf" if is_pdf else (f.content_type or "image/jpeg")))
    try:
        items = agents.recognize_menu(images)
    except Exception as e:
        raise HTTPException(500, f"Не удалось распознать меню: {e}")
    if mode == "append":
        memory.add_menu_items(items)
    else:
        memory.replace_menu(items)
    return {"recognized": len(items), "menu": memory.list_menu()}


# ---------- продажи Paloma365 ----------
@app.get("/api/sales")
def get_sales(period: str = "week", loc: str = "all"):
    try:
        return paloma.report(period, loc)
    except Exception as e:
        raise HTTPException(502, str(e))


@app.get("/api/shifts")
def get_shifts(period: str = "week", loc: str = "all"):
    try:
        return paloma.shift_report(period, loc)
    except Exception as e:
        raise HTTPException(502, str(e))


@app.get("/api/orders")
def get_orders(period: str = "today", loc: str = "all"):
    try:
        return paloma.orders(period, loc)
    except Exception as e:
        raise HTTPException(502, str(e))


@app.get("/api/orders/{acc}/{oid}")
def get_order(acc: int, oid: str):
    try:
        return paloma.order_detail(acc, oid)
    except Exception as e:
        raise HTTPException(502, str(e))


@app.get("/api/items")
def get_items(period: str = "week", loc: str = "all"):
    try:
        return paloma.items_report(period, loc)
    except Exception as e:
        raise HTTPException(502, str(e))


@app.get("/api/locations")
def get_locations():
    try:
        return {"connected": paloma.connected(), "locations": paloma.locations() if paloma.connected() else [], "points": memory.points()}
    except Exception as e:
        raise HTTPException(502, str(e))


# ---------- склад ----------
class StockIn(BaseModel):
    name: str
    category: str = ""
    qty: float = 0
    unit: str = "pcs"
    min_qty: float | None = None
    point: str = ""
    price: float | None = None


class MoveIn(BaseModel):
    amount: float
    unit: str = ""
    note: str = ""


class PointsIn(BaseModel):
    points: list[str]


@app.get("/api/stock")
def stock_get(point: str = ""):
    return {"items": memory.stock_list(point), "points": memory.points()}


@app.post("/api/stock")
def stock_post(body: StockIn):
    if not body.name.strip():
        raise HTTPException(400, "Введите название")
    memory.stock_add(body.model_dump())
    return {"items": memory.stock_list()}


@app.put("/api/stock/{sid}")
def stock_put(sid: int, body: StockIn):
    memory.stock_update(sid, body.model_dump())
    return {"items": memory.stock_list()}


@app.post("/api/stock/{sid}/move")
def stock_mv(sid: int, body: MoveIn):
    try:
        memory.stock_move(sid, body.amount, body.unit, body.note)
    except ValueError as e:
        raise HTTPException(400, str(e))
    return {"items": memory.stock_list()}


@app.delete("/api/stock/{sid}")
def stock_del(sid: int):
    memory.stock_delete(sid)
    return {"items": memory.stock_list()}


# ---------- закуп ----------
class SupplierIn(BaseModel):
    name: str
    active: bool = True


class PurchaseIn(BaseModel):
    supplier_id: int
    kind: str = "buy"
    amount: float
    day: str = ""
    point: str = ""
    note: str = ""


def _sup_payload():
    return {"suppliers": memory.supplier_list(), "points": memory.points()}


@app.get("/api/suppliers")
def suppliers_get():
    return _sup_payload()


@app.post("/api/suppliers")
def suppliers_post(body: SupplierIn):
    try:
        memory.supplier_add(body.name)
    except ValueError as e:
        raise HTTPException(400, str(e))
    return _sup_payload()


@app.put("/api/suppliers/{sid}")
def suppliers_put(sid: int, body: SupplierIn):
    try:
        memory.supplier_update(sid, body.name, body.active)
    except ValueError as e:
        raise HTTPException(400, str(e))
    return _sup_payload()


@app.delete("/api/suppliers/{sid}")
def suppliers_del(sid: int):
    memory.supplier_delete(sid)
    return _sup_payload()


def _year(year: int) -> int:
    return year if 2000 <= year <= 2100 else memory.local_now().year


def _with_revenue(rep: dict) -> dict:
    """Добавить в отчёт закупа выручку точек по сменам Paloma (по рабочим дням)."""
    from datetime import date, timedelta
    to = (date.fromisoformat(rep["to"]) - timedelta(days=1)).isoformat()
    try:
        rv = paloma.revenue(rep["from"], to)
    except Exception as e:
        rv = {"connected": paloma.connected(), "points": {}, "errors": [str(e)]}
    pts = rv.get("points", {})
    if rep.get("point"):
        pts = {k: v for k, v in pts.items() if k == rep["point"]}
    rows = {(r["day"], r["point"]): r for r in rep["daily"]}
    for p, days in pts.items():
        for d, v in days.items():
            if v["total"] and (d, p) not in rows:
                rows[(d, p)] = {"day": d, "point": p, "cells": {}, "total": 0.0}
            if (d, p) in rows:
                rows[(d, p)]["revenue"] = v
    order = {p: i for i, p in enumerate(memory.points())}
    rep["daily"] = sorted(rows.values(), key=lambda r: (r["day"], -order.get(r["point"], 99)), reverse=True)
    by_point = {}
    for r in rep["daily"]:
        x = by_point.setdefault(r["point"] or "", {"buy": 0.0, "revenue": 0.0})
        x["buy"] += r["total"]
        x["revenue"] += (r.get("revenue") or {}).get("total", 0.0)
    rep["by_point"] = by_point
    rep["revenue_total"] = sum(x["revenue"] for x in by_point.values())
    rep["revenue_on"] = bool(rv.get("connected"))
    rep["revenue_errors"] = rv.get("errors", [])
    return rep


@app.get("/api/purchases")
def purchases_get(year: int = 0, month: int = 0, point: str = "", rev: int = 0):
    rep = memory.purchase_report(_year(year), month if 1 <= month <= 12 else 0, point)
    return _with_revenue(rep) if rev else rep


class DayIn(BaseModel):
    day: str
    cells: dict


def _day_revenue(day: str) -> dict:
    try:
        rv = paloma.revenue(day, day)
    except Exception as e:
        return {"revenue_on": paloma.connected(), "revenue": {}, "revenue_errors": [str(e)]}
    return {"revenue_on": bool(rv.get("connected")), "revenue_errors": rv.get("errors", []),
            "revenue": {p: v[day] for p, v in rv.get("points", {}).items() if day in v}}


@app.get("/api/purchases/days")
def purchases_days():
    """Все сохранённые дни закупа — для списка «Сохранённые дни»."""
    return {"daily": memory.purchase_days_all(), "points": memory.points()}


@app.get("/api/purchases/shares")
def purchases_shares(day: str = "", days: int = 1):
    """Доля каждой точки в выручке (по сменам) за `days` дней, заканчивая `day` — чтобы делить закуп."""
    from datetime import date, timedelta
    try:
        end = date.fromisoformat(day) if day else memory.local_now().date()
    except ValueError:
        raise HTTPException(400, "Неверная дата")
    days = max(1, min(days, 92))
    start = end - timedelta(days=days - 1)
    rv = paloma.revenue(start.isoformat(), end.isoformat())
    tot = {p: sum(v["total"] for v in d.values()) for p, d in rv.get("points", {}).items()}
    pts = memory.points()
    rev = {p: tot.get(p, 0.0) for p in pts}
    all_ = sum(rev.values())
    return {"connected": rv.get("connected", False), "from": start.isoformat(), "to": end.isoformat(), "revenue": rev, "total": all_,
            "shares": {p: (v / all_ if all_ else 0.0) for p, v in rev.items()}, "errors": rv.get("errors", [])}


@app.get("/api/purchases/day")
def purchases_day_get(day: str = "", rev: int = 0):
    try:
        d = memory.purchase_day_get(day or memory.local_now().date().isoformat())
    except ValueError:
        raise HTTPException(400, "Неверная дата")
    return {**d, **_day_revenue(d["day"])} if rev else d


@app.post("/api/purchases/day")
def purchases_day_post(body: DayIn):
    try:
        n = memory.purchase_day_save(body.day, body.cells)
    except ValueError:
        raise HTTPException(400, "Неверная дата")
    return {**memory.purchase_day_get(body.day), "ok": True, "count": n}


@app.post("/api/purchases")
def purchases_post(body: PurchaseIn):
    try:
        memory.purchase_add(body.model_dump())
    except ValueError as e:
        raise HTTPException(400, str(e))
    return {"ok": True}


@app.put("/api/purchases/{pid}")
def purchases_put(pid: int, body: PurchaseIn):
    try:
        memory.purchase_update(pid, body.model_dump())
    except ValueError as e:
        raise HTTPException(400, str(e))
    return {"ok": True}


@app.delete("/api/purchases/{pid}")
def purchases_del(pid: int):
    memory.purchase_delete(pid)
    return {"ok": True}


@app.get("/api/purchases/pdf")
def purchases_pdf(year: int = 0, month: int = 0, point: str = "", lang: str = "ru", day: str = ""):
    from urllib.parse import quote

    import purchases_pdf as ppdf

    y, m = _year(year), (month if 1 <= month <= 12 else 0)
    try:
        data = ppdf.build(memory.purchase_report(y, m, point, day), lang)
    except FileNotFoundError as e:
        raise HTTPException(500, str(e))
    except ValueError:
        raise HTTPException(400, "Неверная дата")
    if day:
        name = f"Закуп_{day[8:10]}.{day[5:7]}.{day[:4]}.pdf"
    else:
        name = f"Закуп_{y}" + (f"_{m:02d}" if m else "") + (f"_{point}" if point else "") + ".pdf"
    return Response(data, media_type="application/pdf", headers={
        "Content-Disposition": f"attachment; filename=\"zakup_{y}.pdf\"; filename*=UTF-8''{quote(name)}"})


# ---------- персонал ----------
class StaffIn(BaseModel):
    name: str
    role: str = ""
    point: str = ""
    shift: str = "day"
    pin: str = ""
    phone: str = ""
    active: bool = True


@app.get("/api/staff")
def staff_get():
    return {"staff": memory.staff_list(), "points": memory.points()}


@app.post("/api/staff")
def staff_post(body: StaffIn):
    if not body.name.strip():
        raise HTTPException(400, "Введите имя")
    try:
        memory.staff_add(body.model_dump())
    except ValueError as e:
        raise HTTPException(400, str(e))
    return {"staff": memory.staff_list()}


@app.put("/api/staff/{sid}")
def staff_put(sid: int, body: StaffIn):
    try:
        memory.staff_update(sid, body.model_dump())
    except ValueError as e:
        raise HTTPException(400, str(e))
    return {"staff": memory.staff_list()}


@app.delete("/api/staff/{sid}")
def staff_del(sid: int):
    memory.staff_delete(sid)
    return {"staff": memory.staff_list()}


def _period_dates(period: str):
    from datetime import timedelta
    t = memory.local_now().date()
    days, back = {"today": (1, 0), "yesterday": (1, 1), "week": (7, 0), "month": (30, 0)}.get(period, (7, 0))
    end = t - timedelta(days=back)
    return (end - timedelta(days=days - 1)).isoformat(), end.isoformat()


# ---------- клиенты: онлайн-заказ, бонусы, промокоды, отзывы, рассылка ----------
class OrderIn(BaseModel):
    point: str = ""
    mode: str = "pickup"
    name: str = ""
    phone: str = ""
    address: str = ""
    items: list = []
    promo: str = ""
    use_bonus: bool = False
    pay: str = "kaspi"
    comment: str = ""


class StatusIn(BaseModel):
    id: int
    status: str


class ReviewIn(BaseModel):
    rating: int
    comment: str = ""
    point: str = ""
    phone: str = ""
    order_id: int = 0
    token: str = ""


class CashierIn(BaseModel):
    phone: str
    name: str = ""
    amount: float = 0
    redeem: float = 0


class CustIn(BaseModel):
    phone: str
    name: str = ""
    note: str = ""


class PromoIn(BaseModel):
    code: str
    kind: str = "pct"
    value: float
    min_sum: float = 0
    date_from: str = ""
    date_to: str = ""
    active: bool = True
    note: str = ""


class TextIn(BaseModel):
    text: str = ""
    segment: str = ""
    goal: str = ""


def _ve(fn, *a):
    try:
        return fn(*a)
    except ValueError as e:
        raise HTTPException(400, str(e))


def _page(name):
    return FileResponse(BASE / name, headers={"Cache-Control": "no-cache"})


@app.get("/m")
def menu_page():
    return _page("menu.html")


@app.get("/r")
def review_page():
    return _page("review.html")


@app.get("/o")
def orders_page():
    return _page("orders.html")


@app.get("/m/api/menu")
def m_menu():
    return customers.public_menu()


@app.post("/m/api/quote")
def m_quote(body: OrderIn):
    return customers.quote(body.model_dump())


@app.post("/m/api/order")
def m_order(body: OrderIn):
    return _ve(customers.create_order, body.model_dump())


@app.get("/m/api/order/{oid}")
def m_order_get(oid: int, t: str = ""):
    o = customers.order_public(oid, t)
    if not o:
        raise HTTPException(404, "Заказ не найден")
    return o


@app.post("/m/api/review")
def m_review(body: ReviewIn):
    return _ve(customers.review_add, body.model_dump())


@app.get("/o/api/orders")
def o_orders(request: Request, point: str = ""):
    _kiosk(request)
    return {"orders": customers.orders(point, active=False, days=1), "points": memory.points()}


@app.post("/o/api/status")
def o_status(body: StatusIn, request: Request):
    _kiosk(request)
    _ve(customers.set_status, body.id, body.status)
    return {"ok": True}


@app.post("/o/api/cashier")
def o_cashier(body: CashierIn, request: Request):
    _kiosk(request)
    return _ve(customers.cashier_bonus, body.model_dump())


@app.get("/o/api/customer")
def o_customer(request: Request, phone: str):
    _kiosk(request)
    c = customers.customer(phone)
    return {"phone": c["phone"], "name": c["name"], "bonus": c["bonus"], "orders": c["orders"]} if c else {"bonus": 0, "orders": 0}


@app.get("/api/crm/summary")
def crm_summary():
    return customers.summary()


@app.get("/api/crm/orders")
def crm_orders(days: int = 7, point: str = ""):
    return {"orders": customers.orders(point, days=days)}


@app.post("/api/crm/status")
def crm_status(body: StatusIn):
    _ve(customers.set_status, body.id, body.status)
    return {"ok": True}


@app.get("/api/crm/customers")
def crm_customers(segment: str = "", q: str = "", sort: str = ""):
    return customers.customers_list(segment, q, sort)


@app.post("/api/crm/customers")
def crm_customer_save(body: CustIn):
    _ve(customers.customer_save, body.model_dump())
    return {"ok": True}


@app.post("/api/crm/import")
def crm_import(body: TextIn):
    n = customers.import_phones(body.text) if body.text.strip() else 0
    n += customers.import_whatsapp()
    return {"added": n}


@app.post("/api/crm/cashier")
def crm_cashier(body: CashierIn):
    return _ve(customers.cashier_bonus, body.model_dump())


@app.get("/api/crm/promos")
def crm_promos():
    return {"promos": customers.promos()}


@app.post("/api/crm/promos")
def crm_promo_add(body: PromoIn):
    _ve(customers.promo_save, body.model_dump())
    return {"promos": customers.promos()}


@app.delete("/api/crm/promos/{pid}")
def crm_promo_del(pid: int):
    customers.promo_delete(pid)
    return {"promos": customers.promos()}


@app.get("/api/crm/reviews")
def crm_reviews(days: int = 60):
    return customers.reviews(days)


@app.post("/api/crm/reviews/{rid}/handle")
def crm_review_handle(rid: int):
    customers.review_handle(rid)
    return customers.reviews()


@app.get("/api/crm/settings")
def crm_settings():
    return customers.settings()


@app.post("/api/crm/settings")
def crm_settings_save(body: dict):
    return customers.settings_save(body)


class GuestIn(BaseModel):
    phone: str
    name: str = ""


@app.get("/api/crm/guest")
def crm_guest(phone: str, history: int = 0):
    g = customers.guest_card(phone)
    if history:
        g["history"] = customers.guest_orders(phone)
    return g


@app.post("/api/crm/guest")
def crm_guest_name(body: GuestIn):
    if not body.name.strip():
        raise HTTPException(400, "Введите имя")
    customers.set_name(body.phone, body.name)
    return customers.guest_card(body.phone)


@app.get("/api/crm/links")
def crm_links(request: Request):
    base = str(request.base_url).rstrip("/")
    if "onrender.com" in base:
        base = base.replace("http://", "https://")
    return {"menu": f"{base}/m", "review": f"{base}/r", "orders": f"{base}/o#k={_kiosk_token(False)}&m=kitchen", "points": memory.points()}


@app.post("/api/crm/ai_text")
def crm_ai_text(body: TextIn):
    """ИИ пишет короткое сообщение для рассылки выбранной группе клиентов."""
    seg = {"sleeping": "клиенты, которые давно не заказывали (вернуть их)", "new": "новые клиенты после первого заказа (заказать снова)",
           "regular": "постоянные клиенты (поблагодарить, удержать)", "vip": "самые ценные клиенты (особое предложение)",
           "lead": "люди, которые писали, но ещё не заказывали"}.get(body.segment, "все клиенты")
    if agents.demo_mode():
        return {"text": "{name}, здравствуйте! Скучаем по Вам! 🌯 Сегодня −15% на любой донер по промокоду BACK15. Закажите онлайн: " + "{menu}"}
    sys_ = ("Ты маркетолог фастфуда Food house (Казахстан). Пиши одно короткое сообщение для WhatsApp: 2–4 предложения, уважительно на «Вы», тепло, "
            "начни с обращения по имени: «{name}, здравствуйте!» (по-казахски «{name}, сәлеметсіз бе!»), "
            "с одним эмодзи, с конкретным предложением и призывом заказать. Можно использовать {name} — имя клиента и {menu} — ссылку на онлайн-меню. "
            "Без выдуманных цен. Отвечай только текстом сообщения на языке запроса.")
    text = agents._ask(sys_ + memory.memory_context()[:6000], f"Кому: {seg}. Цель: {body.goal or 'вернуть клиента и получить заказ'}.", 400)
    return {"text": text.strip()}


# ---------- накладные по фото ----------
class InvoiceIn(BaseModel):
    day: str
    supplier_id: int
    total: float
    split: dict
    loc: str = ""
    lines: list[dict]
    force: bool = False


@app.post("/api/invoices/read")
def invoice_read(files: list[UploadFile] = File(...)):
    """Прочитать фото. Ничего не сохраняет: владелец сначала проверяет."""
    images = []
    for f in files[:5]:
        data = f.file.read(25 * 1024 * 1024 + 1)
        kind = ("application/pdf" if data[:5] == b"%PDF-" else "image/jpeg" if data[:3] == b"\xff\xd8\xff" else "image/png" if data[:4] == b"\x89PNG"
                else "image/webp" if data[8:12] == b"WEBP" else "")
        if not kind:
            raise HTTPException(400, "Нужно фото (JPG, PNG) или PDF")
        if len(data) > (25 if kind == "application/pdf" else 5) * 1024 * 1024:
            raise HTTPException(400, "Файл слишком большой")
        images.append((data, kind))
    try:
        return agents.recognize_invoice(images, inventory.items(), memory.supplier_list(active_only=True))
    except json.JSONDecodeError:
        raise HTTPException(502, "Не получилось прочитать накладную. Попробуйте ещё раз или снимите чётче")
    except ValueError as e:
        raise HTTPException(400, str(e))
    except Exception as e:
        print("invoice_read:", e)
        raise HTTPException(502, "Распознавание сейчас не отвечает. Проверьте ключ и баланс Anthropic и попробуйте ещё раз")


@app.get("/api/invoices")
def invoices_get():
    return {"invoices": invoices.recent()}


@app.post("/api/invoices")
def invoices_post(body: InvoiceIn):
    try:
        iid = invoices.save(body.model_dump())
    except invoices.Duplicate as e:
        raise HTTPException(409, str(e))
    except ValueError as e:
        raise HTTPException(400, str(e))
    return {"ok": True, "id": iid}


@app.delete("/api/invoices/{iid}")
def invoices_del(iid: int):
    try:
        invoices.delete(iid)
    except ValueError as e:
        raise HTTPException(404, str(e))
    return {"ok": True}


# ---------- учёт продуктов: склад → цех → точки → продажи ----------
class InvRecipe(BaseModel):
    item_id: int
    out_qty: float
    out_unit: str = "kg"
    ingredients: list = []


class InvProduce(BaseModel):
    recipe_id: int
    qty: float
    unit: str = "kg"
    day: str = ""
    who: str = ""


def _inv(fn, *a):
    try:
        fn(*a)
    except ValueError as e:
        raise HTTPException(400, str(e))
    return inventory.state()


def _inv_sync_bg():
    """Списать продажи по техкартам за закрытые дни — в фоне, чтобы страница не ждала Paloma."""
    if not paloma.connected():
        return
    import threading

    def run():
        try:
            inventory.sync_sales(lambda a, b: paloma.items_sold(a, b).get("points", {}))
        except Exception:
            pass
    threading.Thread(target=run, daemon=True).start()


@app.get("/api/inv")
def inv_get():
    _inv_sync_bg()
    return inventory.state()


@app.post("/api/inv/recipes")
def inv_recipe(body: InvRecipe):
    return _inv(inventory.recipe_save, body.model_dump())


@app.delete("/api/inv/recipes/{rid}")
def inv_recipe_del(rid: int):
    return _inv(inventory.recipe_delete, rid)


@app.post("/api/inv/produce")
def inv_produce(body: InvProduce):
    return _inv(inventory.produce, body.model_dump())


@app.post("/api/inv/import")
def inv_import(file: UploadFile = File(...), go: int = Form(0)):
    """go=0 — только проверить файл и показать, что изменится; go=1 — загрузить."""
    import stock_import
    data = file.file.read(5 * 1024 * 1024 + 1)
    if len(data) > 5 * 1024 * 1024:
        raise HTTPException(400, "Файл слишком большой")
    try:
        p = stock_import.parse(data)
        if not go:
            return {"plan": stock_import.plan(p)}
        done = stock_import.apply(p)
        return {**inventory.state(), "imported": done}
    except ValueError as e:
        raise HTTPException(400, str(e))


# ---------- разделы «Склад», «Ингредиенты», «Техкарты» ----------
def _range30(frm: str, to: str) -> tuple:
    from datetime import date
    t = memory.local_now().date()
    try:
        a, b = date.fromisoformat(frm or t.isoformat()), min(t, date.fromisoformat(to or t.isoformat()))
    except ValueError:
        raise HTTPException(400, "Проверьте даты")
    if a > b:
        raise HTTPException(400, "Первая дата позже второй")
    return a.isoformat(), b.isoformat()


@app.get("/api/wh")
def wh_get(frm: str = "", to: str = "", fresh: int = 0):
    a, b = _range30(frm, to)
    _inv_sync_bg()
    return stockroom.overview(a, b, bool(fresh))


@app.get("/api/wh/history")
def wh_history(place: str = "", frm: str = "", to: str = ""):
    return stockroom.history(place, *_range30(frm, to))


@app.get("/api/wh/buy")
def wh_buy():
    return stockroom.buy_list()


@app.delete("/api/wh/moves/{mid}")
def wh_move_del(mid: int):
    _ve(stockroom.move_delete, mid)
    return {"ok": True}


@app.post("/api/wh/entry")
def wh_entry(body: dict = Body(...)):
    return {"n": _ve(stockroom.entry, body)}


@app.post("/api/wh/transfer")
def wh_transfer(body: dict = Body(...)):
    return {"n": _ve(stockroom.transfer, body)}


@app.post("/api/wh/clear")
def wh_clear(body: dict = Body(...)):
    return {"n": _ve(stockroom.clear, body.get("place"))}


@app.post("/api/wh/items")
def wh_item_add(body: dict = Body(...)):
    _ve(stockroom.item_add, body)
    return {"ok": True}


@app.put("/api/wh/items")
def wh_items_save(body: dict = Body(...)):
    return {"n": _ve(stockroom.items_save, body)}


@app.delete("/api/wh/items/{iid}")
def wh_item_del(iid: int):
    _ve(stockroom.item_remove, iid)
    return {"ok": True}


@app.get("/api/cards")
def cards_get():
    return stockroom.dish_list()


@app.put("/api/cards")
def cards_put(body: dict = Body(...)):
    _ve(stockroom.card_save, body)
    return {"ok": True}


@app.post("/api/cards/glue")
def cards_glue(body: dict = Body(...)):
    _ve(stockroom.glue, body)
    return {"ok": True}


@app.post("/api/cards/unglue")
def cards_unglue(body: dict = Body(...)):
    stockroom.unglue(str(body.get("alias") or ""))
    return {"ok": True}


@app.get("/api/inv/control")
def inv_control(period: str = "week", frm: str = "", to: str = ""):
    a, b = _dds_range(period, frm, to)
    try:
        sold = paloma.items_sold(a, b)
    except Exception as e:
        sold = {"connected": paloma.connected(), "points": {}, "errors": [str(e)]}
    rep = inventory.control(a, b, sold.get("points", {}), stockroom.live()[0])
    rep.update({"paloma": sold.get("connected", False), "errors": sold.get("errors", [])})
    return rep


# ---------- ДДС ----------
class CashIn(BaseModel):
    day: str = ""
    kind: str = "out"
    category: str = ""
    point: str = ""
    amount: float
    note: str = ""
    monthly: bool = False


def _dds_range(period: str, frm: str = "", to: str = ""):
    from datetime import date, timedelta
    t = memory.local_now().date()
    if frm and to:
        return frm[:10], to[:10]
    if period == "today":
        return t.isoformat(), t.isoformat()
    if period == "yesterday":
        y = t - timedelta(days=1)
        return y.isoformat(), y.isoformat()
    if period == "week":
        return (t - timedelta(days=6)).isoformat(), t.isoformat()
    if period == "prev_month":
        last = t.replace(day=1) - timedelta(days=1)
        return last.replace(day=1).isoformat(), last.isoformat()
    return t.replace(day=1).isoformat(), t.isoformat()          # этот месяц


@app.get("/api/dds")
def dds_get(period: str = "month", point: str = "", frm: str = "", to: str = ""):
    a, b = _dds_range(period, frm, to)
    try:
        rv = paloma.revenue(a, b)
        rev = {p: {d: v["total"] for d, v in dd.items()} for p, dd in rv.get("points", {}).items()}
        errs, on = rv.get("errors", []), rv.get("connected", False)
    except Exception as e:
        rev, errs, on = {}, [str(e)], paloma.connected()
    rep = memory.dds_report(a, b, point, rev)
    rep.update({"paloma": on, "errors": errs, "points": memory.points()})
    return rep


@app.get("/api/profit")
def profit_get(period: str = "month", point: str = "", frm: str = "", to: str = ""):
    a, b = _dds_range(period, frm, to)
    errs = []
    try:
        rv = paloma.revenue(a, b)
        rev = {p: {d: v["total"] for d, v in dd.items()} for p, dd in rv.get("points", {}).items()}
        errs += rv.get("errors", [])
        sd = paloma.items_sold_days(a, b)
        errs += sd.get("errors", [])
        sold = sd.get("days", {})
        mode = sd.get("mode", "")
    except Exception as e:
        rev, sold, mode = {}, {}, ""
        errs.append(str(e))
    rep = inventory.profit(rev, sold, point)
    try:  # постоянные расходы (зарплата, аренда, налог…) — те же, что в ДДС
        dd = memory.dds_report(a, b, point, rev)
        fx = {p: v.get("fixed", {}) for p, v in dd["by_point"]}
        for p, v in rep["by_point"].items():
            v["fixed"] = fx.get(p, {})
        tf = {}
        for v in fx.values():
            for c, x in v.items():
                tf[c] = tf.get(c, 0) + x
        rep["total"]["fixed"] = tf
        rep["fixed_cats"] = memory.FIXED_CATS
    except Exception as e:
        errs.append(f"постоянные расходы: {e}")
    rep.update({"from": a, "to": b, "paloma": paloma.connected(), "errors": errs, "points": memory.points(), "sold_mode": mode})
    return rep


class CostIn(BaseModel):
    name: str
    cost: float = 0
    parts: list[dict] = []


@app.post("/api/profit/cost")
def profit_cost(body: CostIn):
    inventory.cost_set(body.name, body.cost, body.parts)
    return {"ok": True}


@app.post("/api/profit/import")
async def profit_import(files: list[UploadFile] = File(...), names: str = Form("[]")):
    """Excel / скриншот / фото себестоимости → черновик для проверки (ничего не сохраняет)."""
    import json as _json
    got = []
    for f in files:
        data = await f.read()
        if len(data) > 20 * 1024 * 1024:
            raise HTTPException(400, f"Файл {f.filename} больше 20 МБ")
        got.append((data, f.content_type or "", f.filename or ""))
    try:
        known = [str(x) for x in _json.loads(names or "[]")][:600]
    except Exception:
        known = []
    known = sorted(set(known) | {r["name"] for r in memory._run("SELECT name FROM item_costs", fetch="all")})
    try:
        items = agents.recognize_costs(got, known)
    except Exception as e:
        raise HTTPException(500, f"Не удалось прочитать файл: {e}")
    return {"items": items, "known": known, "demo": agents.demo_mode()}


class CostsBulkIn(BaseModel):
    items: list[dict]


@app.post("/api/profit/costs")
def profit_costs_bulk(body: CostsBulkIn):
    n = 0
    for x in body.items:
        if str(x.get("name", "")).strip() and (float(x.get("cost") or 0) > 0 or x.get("parts")):
            inventory.cost_set(x["name"], x.get("cost") or 0, x.get("parts") or [])
            n += 1
    return {"saved": n}


class SalaryIn(BaseModel):
    point: str
    amount: float = 0
    start: str = ""


@app.post("/api/dds/salary")
def dds_salary(body: SalaryIn):
    try:
        memory.salary_rate_set(body.point, body.amount, body.start or memory.local_now().date().isoformat())
    except ValueError:
        raise HTTPException(400, "Неверная дата")
    return {"ok": True}


class FixedIn(BaseModel):
    point: str
    category: str
    amount: float = 0
    start: str = ""
    kind: str = "day"


@app.post("/api/dds/fixed")
def dds_fixed(body: FixedIn):
    if body.category not in memory.FIXED_CATS:
        raise HTTPException(400, "Неизвестная категория")
    try:
        memory.fixed_rate_set(body.point, body.category, body.amount, body.start or memory.local_now().date().isoformat(), body.kind)
    except ValueError:
        raise HTTPException(400, "Неверная дата")
    return {"ok": True}


@app.post("/api/dds/ops")
def dds_add(body: CashIn):
    try:
        memory.cash_add(body.model_dump())
    except ValueError as e:
        raise HTTPException(400, str(e))
    return {"ok": True}


@app.put("/api/dds/ops/{oid}")
def dds_put(oid: int, body: CashIn):
    try:
        memory.cash_update(oid, body.model_dump())
    except ValueError as e:
        raise HTTPException(400, str(e))
    return {"ok": True}


@app.delete("/api/dds/ops/{oid}")
def dds_del(oid: int):
    memory.cash_delete(oid)
    return {"ok": True}


@app.get("/api/attendance")
def attendance_get(period: str = "today", point: str = ""):
    f, t = _period_dates(period)
    return memory.attendance_report(f, t, point)


@app.get("/api/ops")
def ops_get(period: str = "today", point: str = ""):
    f, t = _period_dates(period)
    return memory.ops_report(f, t, point)


# ---------- страницы точки: отметка, кухня, курьер (вход по PIN, без пароля владельца) ----------
class CheckIn(BaseModel):
    pin: str
    kind: str = "auto"
    lat: float | None = None
    lng: float | None = None


class MarkIn(BaseModel):
    pin: str = ""
    point: str = ""
    order_key: str
    kind: str
    number: str | None = None
    created: str | None = None
    total: float | None = None


@app.get("/p")
def point_page():
    return FileResponse(BASE / "point.html")


# ---------- отметка по лицу: планшет-киоск на точке ----------
FACE_FILES = {
    "face-api.esm.js": "text/javascript",
    "tiny_face_detector_model-weights_manifest.json": "application/json", "tiny_face_detector_model.bin": "application/octet-stream",
    "face_landmark_68_tiny_model-weights_manifest.json": "application/json", "face_landmark_68_tiny_model.bin": "application/octet-stream",
    "face_recognition_model-weights_manifest.json": "application/json", "face_recognition_model.bin": "application/octet-stream",
}


def _kiosk_token(admin: bool = False) -> str:
    """Два ключа: кухня — только отметка; админ — ещё и регистрация сотрудников."""
    tag = "kiosk-admin" if admin else "kiosk"
    return hashlib.sha256(f"{tag}:{PASSWORD}".encode()).hexdigest() if PASSWORD else ("open-admin" if admin else "open")


def _kiosk(request: Request, admin: bool = False):
    tok = request.headers.get("x-kiosk", "")
    ok = tok == _kiosk_token(True) or (not admin and tok == _kiosk_token(False))
    if PASSWORD and not ok:
        raise HTTPException(401, "Регистрация — только по админ-ссылке" if admin and tok == _kiosk_token(False) else "Планшет не активирован — откройте ссылку из раздела «Персонал»")


class KioskAct(BaseModel):
    password: str = ""


class FaceReg(BaseModel):
    pin: str
    descriptors: list


class FaceNew(BaseModel):
    name: str
    role: str = ""
    point: str = ""
    shift: str = "day"
    descriptors: list


class FaceCheck(BaseModel):
    staff_id: int
    kind: str = "auto"
    photo: str = ""
    distance: float = 0.0


@app.get("/face")
def face_page():
    return FileResponse(BASE / "face.html", headers={"Cache-Control": "no-cache"})


@app.get("/face/{name}")
def face_file(name: str):
    if name not in FACE_FILES or not (BASE / name).exists():
        raise HTTPException(404, f"Нет файла {name} — загрузите его в GitHub")
    return FileResponse(BASE / name, media_type=FACE_FILES[name], headers={"Cache-Control": "public, max-age=2592000"})


@app.post("/face/api/activate")
def face_activate(body: KioskAct):
    if PASSWORD and body.password.strip() != PASSWORD:
        raise HTTPException(400, "Неверный пароль")
    return {"token": _kiosk_token(True), "mode": "admin", "points": memory.points()}


@app.get("/api/kiosk_link")
def kiosk_link(request: Request):
    """Ссылка для планшета: владелец (уже вошёл на сайт) отправляет её на планшет — пароль вводить не нужно."""
    base = str(request.base_url).rstrip("/").replace("http://", "https://") if "onrender.com" in str(request.base_url) else str(request.base_url).rstrip("/")
    return {"admin": f"{base}/face#k={_kiosk_token(True)}&m=admin", "kitchen": f"{base}/face#k={_kiosk_token(False)}&m=kitchen"}


@app.get("/face/api/faces")
def face_list(request: Request):
    _kiosk(request)
    return {"faces": memory.faces_for_kiosk(), "points": memory.points()}


@app.post("/face/api/register_new")
def face_register_new(body: FaceNew, request: Request):
    _kiosk(request, admin=True)
    try:
        return memory.staff_register_face(body.name, body.role, body.point, body.descriptors, body.shift)
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.post("/face/api/register")
def face_register(body: FaceReg, request: Request):
    _kiosk(request, admin=True)
    st = memory.staff_by_pin(body.pin)
    if not st:
        raise HTTPException(400, "Неверный PIN")
    try:
        memory.staff_set_face(st["id"], body.descriptors)
    except ValueError as e:
        raise HTTPException(400, str(e))
    return {"name": st["name"], "id": st["id"]}


@app.get("/face/api/next")
def face_next(staff_id: int, request: Request):
    _kiosk(request)
    st = memory.staff_get(staff_id)
    if not st:
        raise HTTPException(404, "Сотрудник не найден")
    return {"kind": memory.next_kind(staff_id), "name": st["name"], "role": st["role"], "point": st["point"]}


@app.post("/face/api/checkin")
def face_checkin(body: FaceCheck, request: Request):
    _kiosk(request)
    st = memory.staff_get(body.staff_id)
    if not st:
        raise HTTPException(404, "Сотрудник не найден")
    kind = body.kind if body.kind in ("in", "out") else memory.next_kind(st["id"])
    try:
        return memory.checkin_staff(st, kind, photo=body.photo, method="face")
    except ValueError as e:
        raise HTTPException(400, str(e))


class ShiftIn(BaseModel):
    shift: str


@app.post("/api/staff/{sid}/shift")
def staff_shift(sid: int, body: ShiftIn):
    memory.staff_set_shift(sid, body.shift)
    return {"staff": memory.staff_list()}


@app.delete("/api/staff/{sid}/face")
def staff_face_clear(sid: int):
    memory.staff_clear_face(sid)
    return {"staff": memory.staff_list()}


@app.get("/api/photo/{pid}")
def photo(pid: int):
    import base64
    img = memory.photo_get(pid)
    if not img:
        raise HTTPException(404, "Фото не найдено")
    head, b64 = img.split(",", 1)
    return Response(base64.b64decode(b64), media_type=head[5:].split(";")[0], headers={"Cache-Control": "private, max-age=86400"})


@app.post("/p/api/checkin")
def p_checkin(body: CheckIn):
    try:
        return memory.checkin(body.pin, body.kind, body.lat, body.lng)
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.post("/p/api/login")
def p_login(body: CheckIn):
    st = memory.staff_by_pin(body.pin)
    if not st:
        raise HTTPException(400, "Неверный PIN")
    return {"name": st["name"], "role": st["role"], "point": st["point"], "points": memory.points()}


def _point_loc(point: str) -> str:
    acc = next((a for a in paloma.accounts() if a["name"] == point), None)
    return f"{acc['idx']}:" if acc else "all"


@app.get("/p/api/orders")
def p_orders(pin: str, point: str = "", mode: str = "kitchen"):
    st = memory.staff_by_pin(pin)
    if not st:
        raise HTTPException(401, "Неверный PIN")
    point = point or st["point"]
    data = paloma.orders("today", _point_loc(point), 120) if paloma.connected() else {"orders": []}
    orders = data.get("orders", [])
    if mode == "courier":
        orders = [o for o in orders if str(o.get("type") or "").lower() in ("delivery", "доставка")] or orders
    keys = [f"{o['acc']}:{o['id']}" for o in orders]
    marks = memory.order_marks(keys)
    for o in orders:
        o["key"] = f"{o['acc']}:{o['id']}"
        o["marks"] = marks.get(o["key"], {})
    return {"point": point, "orders": orders, "errors": data.get("errors", [])}


@app.post("/p/api/mark")
def p_mark(body: MarkIn):
    st = memory.staff_by_pin(body.pin)
    if not st:
        raise HTTPException(401, "Неверный PIN")
    if body.kind not in ("ready", "picked", "delivered"):
        raise HTTPException(400, "kind")
    try:
        memory.order_event(body.order_key, body.kind, body.point or st["point"], body.number, st["id"], body.created, body.total)
    except ValueError as e:
        raise HTTPException(400, str(e))
    return {"ok": True}


@app.post("/api/points")
def points_set(body: PointsIn):
    memory.set_points(body.points)
    return {"points": memory.points()}


@app.get("/api/sales/raw")
def sales_raw(group_by: str = "day", days: int = 7, metrics: str = "net,orders"):
    try:
        return paloma.raw(group_by, days, metrics)
    except Exception as e:
        raise HTTPException(502, str(e))


@app.get("/api/sales/catalog")
def sales_catalog():
    try:
        return paloma.metrics_catalog()
    except Exception as e:
        raise HTTPException(502, str(e))


@app.get("/api/sales/check")
def check_sales():
    return paloma.check()


# ---------- WhatsApp ----------
@app.get("/webhook/whatsapp")
def wa_verify(request: Request):
    q = request.query_params
    token = whatsapp.cfg("WA_VERIFY_TOKEN")
    if q.get("hub.mode") == "subscribe" and token and hmac.compare_digest(q.get("hub.verify_token", ""), token):
        return HTMLResponse(q.get("hub.challenge", ""))
    raise HTTPException(403, "verify token mismatch")


@app.post("/webhook/whatsapp")
async def wa_incoming(request: Request, background: BackgroundTasks):
    body = await request.body()
    if not whatsapp.verify_signature(body, request.headers.get("X-Hub-Signature-256", "")):
        raise HTTPException(401, "bad signature")
    try:
        payload = json.loads(body or b"{}")
    except ValueError:
        raise HTTPException(400, "bad json")
    background.add_task(whatsapp.handle_webhook, payload)
    return {"ok": True}


@app.get("/api/wa/chats")
def wa_chats():
    chats = memory.wa_chats()
    try:  # имя из базы клиентов важнее имени из профиля WhatsApp
        names = {r["phone"]: r["name"] for r in memory._run("SELECT phone, name FROM customers WHERE name IS NOT NULL AND name <> ''", fetch="all")}
        for c in chats:
            c["name"] = names.get(customers.norm_phone(c["phone"])) or c["name"]
    except Exception:
        pass
    return {"connected": whatsapp.connected(), "autoreply": whatsapp.autoreply_on(), "chats": chats}


@app.get("/api/wa/history")
def wa_history(phone: str):
    return memory.wa_history(phone, 200)


@app.post("/api/wa/reply")
def wa_reply(body: ReplyIn):
    if not body.text.strip():
        raise HTTPException(400, "Пустое сообщение")
    try:
        whatsapp.send_text(body.phone, body.text.strip())
    except Exception as e:
        raise HTTPException(502, str(e))
    memory.wa_add(body.phone, "out", body.text.strip(), author="менеджер")
    return memory.wa_history(body.phone, 200)


@app.post("/api/wa/autoreply")
def wa_autoreply(body: ToggleIn):
    memory.set_setting("wa_autoreply", "1" if body.on else "0")
    return {"autoreply": body.on}


@app.post("/api/wa/ideas")
def wa_ideas(lang: str = "ru"):
    try:
        return {"text": whatsapp.ideas("kk" if lang == "kk" else "ru")}
    except Exception as e:
        raise HTTPException(500, str(e))


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("PORT", "8000"))
    print(f"\n  Food house запущен: http://localhost:{port}\n")
    uvicorn.run(app, host="0.0.0.0", port=port)
