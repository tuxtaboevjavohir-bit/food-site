"""Заказ поставщикам: раз в день в WhatsApp-группу поставщика уходит список «до нормы склада» (через Green API).

Переменные окружения: GREEN_API_ID (idInstance), GREEN_API_TOKEN (apiTokenInstance), GREEN_API_URL (необязательно).
"""
import json
import os
import threading
import time

import httpx

import inventory as inv
import memory
import stockroom
from invoices import _tx
from memory import _run, local_now

WINDOW = 3          # часов после назначенного времени ещё пробуем отправить
DAYS, MONTHS = "Пн Вт Ср Чт Пт Сб Вс".split(), "янв фев мар апр мая июн июл авг сен окт ноя дек".split()


def init():
    _run("CREATE TABLE IF NOT EXISTS inv_suppliers (name TEXT PRIMARY KEY, chat TEXT NOT NULL DEFAULT '', hour INTEGER NOT NULL DEFAULT 8, sent_day TEXT, sent_at TEXT, error TEXT)")
    raw = os.getenv("SUPPLIER_SEED", "").strip()        # одноразово: группы поставщиков, чтобы не хранить их в открытом коде
    if raw and not memory.get_setting("inv_suppliers_v1", ""):
        for n, chat, hour in json.loads(raw):
            _run("INSERT INTO inv_suppliers(name, chat, hour) VALUES (?, ?, ?) ON CONFLICT (name) DO NOTHING", (n, chat, hour))
        memory.set_setting("inv_suppliers_v1", local_now().isoformat())


def connected() -> bool:
    return bool(os.getenv("GREEN_API_ID", "").strip() and os.getenv("GREEN_API_TOKEN", "").strip())


def auto_on() -> bool:
    return memory.get_setting("orders_auto", "") == "1"


class Unsure(RuntimeError):
    """Ответа нет: сообщение могло уйти, повторять нельзя."""


def api(method: str, body: dict | None = None, wait: int = 40, tail: str = "", verb: str = ""):
    """Запрос к Green API. Адрес содержит токен, поэтому текст ошибки httpx наружу не отдаём."""
    host = os.getenv("GREEN_API_URL", "").strip().rstrip("/") or "https://api.green-api.com"
    if not connected():
        raise RuntimeError("Green API не подключён")
    url = f"{host}/waInstance{os.environ['GREEN_API_ID'].strip()}/{method}/{os.environ['GREEN_API_TOKEN'].strip()}{tail}"
    try:
        r = httpx.delete(url, timeout=wait) if verb == "DELETE" else httpx.get(url, timeout=wait) if body is None else httpx.post(url, json=body, timeout=wait)
    except httpx.ConnectError:
        raise RuntimeError("Green API недоступен") from None
    except httpx.HTTPError:
        raise Unsure("Green API не ответил. Проверьте группу: сообщение могло уйти") from None
    if r.status_code in (401, 403):
        raise RuntimeError("Green API не принял ключи: проверьте GREEN_API_ID и GREEN_API_TOKEN")
    if r.status_code >= 400:
        raise RuntimeError(f"Green API вернул ошибку {r.status_code}")
    return r


def _send(chat: str, text: str):
    api("sendMessage", {"chatId": chat, "message": text})


def _q(v: float, unit: str) -> str:
    big = unit != "pcs" and v >= 1000
    x = f"{v / 1000 if big else v:.{2 if big else 1 if unit == 'pcs' else 0}f}"
    x = x.rstrip("0").rstrip(".") if "." in x else x
    return x.replace(".", ",") + " " + ({"g": "кг", "ml": "л"}[unit] if big else {"g": "г", "ml": "мл", "pcs": "шт"}[unit])


def lists() -> dict:
    """{поставщик: [строки]}; без поставщика — ключ ''."""
    out = {}
    for x in stockroom.buy_list(strict=True)["buy"]:
        out.setdefault(x["supplier"], []).append(x)
    return out


def text(name: str, rows: list) -> str:
    d = local_now().date()
    t = f"🛒 *Заказ на {DAYS[d.weekday()]}, {d.day} {MONTHS[d.month - 1]}* — {name}\n"
    for by, h in (("norm", "До нормы склада"), ("sales", "Продано вчера")):
        r = [x for x in rows if x["by"] == by]
        if r:
            t += f"\n{h}\n" + "\n".join(f"• {x['name']} — *{_q(x['qty'], x['unit'])}*" for x in r) + "\n"
    return t + f"\nВсего позиций: {len(rows)}.\nFOODHOUSE"


def state() -> dict:
    n = {}
    for i in inv.items():
        n[i["supplier"] or ""] = n.get(i["supplier"] or "", 0) + 1
    try:
        ls, err = lists(), ""
    except ValueError as e:
        ls, err = {}, str(e)
    sup = [dict(r, items=n.get(r["name"], 0), text=text(r["name"], ls[r["name"]]) if ls.get(r["name"]) else "") for r in _run("SELECT * FROM inv_suppliers", fetch="all")]
    sup.sort(key=lambda r: r["name"].lower())
    known = {r["name"] for r in sup}
    rest = [x for k, v in ls.items() if k not in known for x in v]
    return {"suppliers": sup, "connected": connected(), "auto": auto_on(), "today": local_now().date().isoformat(), "rest": text("без поставщика", rest) if rest else "", "error": err}


def _clean(d: dict) -> tuple:
    name = " ".join(str(d.get("name") or "").split())[:80]
    chat = str(d.get("chat") or "").strip()
    if len(name) < 2:
        raise ValueError("Впишите название поставщика")
    a, _, b = chat.partition("@")
    if chat and not (a.replace("-", "").isdigit() and b in ("g.us", "c.us")):
        raise ValueError("Id группы выглядит так: 120363…@g.us")
    hour = int(d.get("hour", 8))
    if not 0 <= hour <= 23:
        raise ValueError("Проверьте время")
    return name, chat, hour


def save(d: dict):
    """Добавить или изменить. Если назначенный час сегодня уже прошёл, первая отправка будет завтра."""
    name, chat, hour = _clean(d)
    old, now = str(d.get("old") or ""), local_now()
    have = _run("SELECT * FROM inv_suppliers", fetch="all")
    cur = next((r for r in have if r["name"] == old), None)
    if old and not cur:
        raise ValueError("Поставщик не найден, обновите страницу")
    if any(r["name"].lower() == name.lower() and r["name"] != old for r in have):
        raise ValueError("Такой поставщик уже есть")
    today = now.date().isoformat()
    day = cur["sent_day"] if cur else None
    if (not cur or cur["hour"] != hour or cur["chat"] != chat) and now.hour >= hour:
        day = today

    def work(q):
        if cur:
            q("UPDATE inv_suppliers SET name = ?, chat = ?, hour = ?, sent_day = ?, error = NULL WHERE name = ?", (name, chat, hour, day, old))
            q("UPDATE inv_items SET supplier = ? WHERE supplier = ?", (name, old))
        else:
            q("INSERT INTO inv_suppliers(name, chat, hour, sent_day) VALUES (?, ?, ?, ?)", (name, chat, hour, day))
    _tx(work)


def remove(name: str):
    if _run("SELECT 1 AS x FROM inv_items WHERE supplier = ? AND active = 1 LIMIT 1", (name,), fetch="one"):
        raise ValueError("Этот поставщик выбран у ингредиентов. Сначала поменяйте его там")
    _run("DELETE FROM inv_suppliers WHERE name = ?", (name,))


def set_auto(on: bool):
    if on and not connected():
        raise ValueError("Сначала подключите Green API")
    now = local_now()
    if on:       # включили после назначенного часа — сегодня не слать, начать с завтра
        _run("UPDATE inv_suppliers SET sent_day = ? WHERE hour <= ?", (now.date().isoformat(), now.hour))
    memory.set_setting("orders_auto", "1" if on else "")


def send(name: str, force: bool = False) -> bool:
    """Отправить заказ одному поставщику. Второй раз за день — только с force."""
    today = local_now().date().isoformat()
    r = _run("SELECT * FROM inv_suppliers WHERE name = ?", (name,), fetch="one")
    if not r:
        raise ValueError("Поставщик не найден")
    if not r["chat"]:
        raise ValueError("Впишите id группы WhatsApp")
    if not connected():
        raise ValueError("Green API не подключён")
    rows = lists().get(name)
    # занять день до отправки: два процесса не отправят один заказ дважды
    got = _run("UPDATE inv_suppliers SET sent_day = ?, error = NULL WHERE name = ? AND (sent_day IS NULL OR sent_day <> ? OR ? = 1) RETURNING name",
               (today, name, today, 1 if force else 0), fetch="one")
    if not got:
        return False
    if not rows:
        if force:
            raise ValueError("Всё в норме, заказывать нечего")
        return False
    try:
        _send(r["chat"], text(name, rows))
    except Unsure as e:
        _run("UPDATE inv_suppliers SET error = ? WHERE name = ?", (str(e), name))
        raise ValueError(str(e))
    except RuntimeError as e:
        _run("UPDATE inv_suppliers SET sent_day = ?, error = ? WHERE name = ?", (r["sent_day"], str(e), name))
        raise ValueError(str(e))
    _run("UPDATE inv_suppliers SET sent_at = ? WHERE name = ?", (local_now().isoformat(timespec="minutes"), name))
    return True


def tick():
    if not auto_on() or not connected():
        return
    now = local_now()
    for r in _run("SELECT * FROM inv_suppliers WHERE chat <> ''", fetch="all"):
        if r["hour"] <= now.hour < r["hour"] + WINDOW and r["sent_day"] != now.date().isoformat():
            try:
                send(r["name"])
            except ValueError as e:
                print("orders:", r["name"], e, flush=True)


def start():
    def loop():
        while True:
            time.sleep(120)
            try:
                tick()
            except Exception as e:
                print("orders tick:", type(e).__name__, flush=True)
    threading.Thread(target=loop, daemon=True).start()
