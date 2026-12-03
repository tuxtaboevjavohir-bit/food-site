"""Клиенты и рост продаж: онлайн-заказы без агрегаторов, база клиентов, бонусы, промокоды, отзывы, рассылки."""
import json
import re
import secrets
from datetime import datetime, timedelta

import memory
from memory import _now, _run, local_now

STATUSES = ["new", "accepted", "cooking", "ready", "delivering", "done", "cancelled"]
DEFAULTS = {"accept": True, "bonus_pct": 5, "bonus_max_pct": 30, "delivery_fee": 0, "min_order": 0, "free_delivery_from": 0,
            "gis_link": "", "google_link": "", "phone": "", "sleep_days": 14, "regular_orders": 3, "hello": "Food house — заказ без комиссий агрегаторов"}


def init():
    pk = "SERIAL PRIMARY KEY" if memory.USE_PG else "INTEGER PRIMARY KEY AUTOINCREMENT"
    _run(f"CREATE TABLE IF NOT EXISTS web_orders (id {pk}, token TEXT, created TEXT, updated TEXT, point TEXT, mode TEXT, name TEXT, phone TEXT, "
         "address TEXT, items TEXT, subtotal REAL, discount REAL, delivery REAL, bonus_used REAL, total REAL, promo TEXT, pay TEXT, comment TEXT, "
         "status TEXT, bonus_earned REAL)")
    _run(f"CREATE TABLE IF NOT EXISTS customers (id {pk}, phone TEXT NOT NULL, name TEXT, created TEXT, first_order TEXT, last_order TEXT, "
         "orders INTEGER NOT NULL DEFAULT 0, total REAL NOT NULL DEFAULT 0, bonus REAL NOT NULL DEFAULT 0, source TEXT, note TEXT)")
    _run(f"CREATE TABLE IF NOT EXISTS bonus_log (id {pk}, phone TEXT, delta REAL, reason TEXT, order_id INTEGER, created TEXT)")
    _run(f"CREATE TABLE IF NOT EXISTS promos (id {pk}, code TEXT NOT NULL, kind TEXT NOT NULL, value REAL NOT NULL, min_sum REAL, "
         "date_from TEXT, date_to TEXT, active INTEGER NOT NULL DEFAULT 1, uses INTEGER NOT NULL DEFAULT 0, note TEXT)")
    _run(f"CREATE TABLE IF NOT EXISTS reviews (id {pk}, created TEXT, point TEXT, order_id INTEGER, phone TEXT, rating INTEGER, comment TEXT, handled INTEGER NOT NULL DEFAULT 0)")
    # name_ok = 1: имя назвал сам клиент (в заказе, в переписке или исправил менеджер); 0 — из профиля WhatsApp
    try:
        _run("ALTER TABLE customers ADD COLUMN IF NOT EXISTS name_ok INTEGER NOT NULL DEFAULT 0" if memory.USE_PG else
             "ALTER TABLE customers ADD COLUMN name_ok INTEGER NOT NULL DEFAULT 0")
    except Exception:
        pass
    _run("UPDATE customers SET name_ok = 1 WHERE name_ok = 0 AND name IS NOT NULL AND name <> '' AND source IN ('онлайн-заказ', 'вручную', 'импорт')")


# ---------- настройки ----------
def settings() -> dict:
    r = _run("SELECT v FROM settings WHERE k = 'crm'", fetch="one")
    s = dict(DEFAULTS)
    if r:
        try:
            s.update(json.loads(r["v"]))
        except Exception:
            pass
    return s


def settings_save(d: dict):
    s = settings()
    for k, v in d.items():
        if k in DEFAULTS:
            dv = DEFAULTS[k]
            s[k] = bool(v) if isinstance(dv, bool) else (float(v or 0) if isinstance(dv, (int, float)) else str(v or "")[:300])
    v = json.dumps(s, ensure_ascii=False)
    if _run("SELECT v FROM settings WHERE k = 'crm'", fetch="one"):
        _run("UPDATE settings SET v = ? WHERE k = 'crm'", (v,))
    else:
        _run("INSERT INTO settings(k, v) VALUES ('crm', ?)", (v,))
    return s


# ---------- телефоны и клиенты ----------
def norm_phone(p: str) -> str:
    d = re.sub(r"\D", "", p or "")
    if len(d) == 11 and d[0] == "8":
        d = "7" + d[1:]
    if len(d) == 10 and d[0] == "7":
        d = "7" + d
    return d if 10 <= len(d) <= 13 else ""


def customer(phone: str, create: bool = False, name: str = "", source: str = ""):
    phone = norm_phone(phone)
    if not phone:
        return None
    c = _run("SELECT * FROM customers WHERE phone = ?", (phone,), fetch="one")
    if not c and create:
        _run("INSERT INTO customers(phone, name, created, source, orders, total, bonus) VALUES (?, ?, ?, ?, 0, 0, 0)", (phone, (name or "")[:60], _now(), source))
        c = _run("SELECT * FROM customers WHERE phone = ?", (phone,), fetch="one")
    elif c and name and not c["name"]:
        _run("UPDATE customers SET name = ? WHERE id = ?", (name[:60], c["id"]))
    return c


def set_name(phone: str, name: str):
    """Имя, которое назвал сам клиент или поправил менеджер, — главное."""
    name = re.sub(r"\s+", " ", (name or "")).strip()[:60]
    c = customer(phone, create=True, name=name)
    if c and name:
        _run("UPDATE customers SET name = ?, name_ok = 1 WHERE id = ?", (name, c["id"]))


def guest_orders(phone: str, limit: int = 20) -> list:
    rows = _run("SELECT id, created, point, items, total, status FROM web_orders WHERE phone = ? ORDER BY id DESC LIMIT ?", (norm_phone(phone), limit), fetch="all")
    return [dict(r, items=json.loads(r["items"] or "[]")) for r in rows]


def guest_card(phone: str) -> dict:
    """Короткая карточка гостя: имя, заказы, бонусы, что любит."""
    c = customer(phone)
    if not c:
        return {"phone": norm_phone(phone), "name": "", "name_ok": False, "orders": 0, "total": 0, "bonus": 0, "last_order": None, "favorites": [], "last_rating": None}
    fav = {}
    for r in _run("SELECT items FROM web_orders WHERE phone = ? AND status = 'done' ORDER BY id DESC LIMIT 30", (c["phone"],), fetch="all"):
        try:
            for l in json.loads(r["items"] or "[]"):
                fav[l["name"]] = fav.get(l["name"], 0) + l.get("qty", 1)
        except Exception:
            pass
    rv = _run("SELECT rating FROM reviews WHERE phone = ? ORDER BY id DESC LIMIT 1", (c["phone"],), fetch="one")
    return {"phone": c["phone"], "name": c["name"] or "", "name_ok": bool(c.get("name_ok")), "orders": c["orders"], "total": c["total"], "bonus": c["bonus"],
            "last_order": c["last_order"], "favorites": [k for k, _ in sorted(fav.items(), key=lambda x: -x[1])[:3]], "last_rating": rv["rating"] if rv else None}


def guest_prompt(phone: str) -> str:
    """Что ИИ-оператор должен знать о госте, чтобы отвечать по имени и с уважением."""
    g = guest_card(phone)
    out = ["\n\nКАРТОЧКА ГОСТЯ (не пересказывай её гостю целиком):"]
    if g["name"] and g["name_ok"]:
        out.append(f"- Гостя зовут {g['name']}. Обращайся по имени и на «Вы» (по-казахски на «Сіз»): например «{g['name']}, здравствуйте!» / «{g['name']}, сәлеметсіз бе!». "
                   "Имя пиши в начале приветствия, но не в каждом предложении.")
    elif g["name"]:
        out.append(f"- В профиле WhatsApp указано «{g['name']}». Если это похоже на настоящее имя — обращайся по нему на «Вы». "
                   "Если это не имя (эмодзи, ник, «Мама» и т.п.) — в первом ответе вежливо спроси, как к гостю обращаться.")
    else:
        out.append("- Имя гостя неизвестно. В первом ответе вежливо спроси, как к нему обращаться (один раз, не настаивай).")
    if g["orders"]:
        out.append(f"- Постоянный гость: заказов {g['orders']}, бонусов на счету {g['bonus']:.0f}. Поблагодари за то, что снова с нами (коротко).")
        if g["favorites"]:
            out.append("- Обычно заказывает: " + ", ".join(g["favorites"]) + ". Можно предложить это же, если уместно.")
    else:
        out.append("- Гость ещё не заказывал — будь особенно приветлив, можно предложить онлайн-меню.")
    if g["last_rating"] and g["last_rating"] <= 3:
        out.append(f"- В прошлый раз гость поставил {g['last_rating']}⭐ — будь особенно внимателен.")
    out.append("- Если гость в этом сообщении назвал своё имя или попросил обращаться иначе, допиши в самом конце ответа отдельной строкой: [ИМЯ: Имя]. "
               "Эта строка служебная, гость её не увидит.")
    return "\n".join(out)


def _bonus(phone, delta, reason, order_id=None):
    if not delta:
        return
    _run("UPDATE customers SET bonus = MAX(0, bonus + ?) WHERE phone = ?" if not memory.USE_PG else
         "UPDATE customers SET bonus = GREATEST(0, bonus + ?) WHERE phone = ?", (round(delta), phone))
    _run("INSERT INTO bonus_log(phone, delta, reason, order_id, created) VALUES (?, ?, ?, ?, ?)", (phone, round(delta), reason, order_id, _now()))


def segment_of(c: dict, s: dict) -> str:
    if not c["orders"]:
        return "lead"
    last = c["last_order"] or c["created"]
    try:
        days = (local_now().replace(tzinfo=None) - datetime.fromisoformat(last[:19])).days
    except Exception:
        days = 0
    if days >= s["sleep_days"]:
        return "sleeping"
    if c["orders"] >= s["regular_orders"]:
        return "regular"
    return "new"


def _favorites_all() -> dict:
    """phone -> [(блюдо, сколько раз)], по выполненным заказам."""
    fav = {}
    for r in _run("SELECT phone, items FROM web_orders WHERE status = 'done'", fetch="all"):
        try:
            d = fav.setdefault(r["phone"], {})
            for l in json.loads(r["items"] or "[]"):
                d[l["name"]] = d.get(l["name"], 0) + l.get("qty", 1)
        except Exception:
            pass
    return {p: sorted(d.items(), key=lambda x: -x[1])[:3] for p, d in fav.items()}


def customers_list(segment: str = "", q: str = "", sort: str = "") -> dict:
    s = settings()
    rows = _run("SELECT * FROM customers ORDER BY last_order DESC, id DESC", fetch="all")
    vip_line = sorted([r["total"] for r in rows if r["total"]], reverse=True)
    vip_min = vip_line[max(0, len(vip_line) // 10 - 1)] if len(vip_line) >= 10 else (vip_line[0] if vip_line else 0)
    out, counts = [], {"all": len(rows), "lead": 0, "new": 0, "regular": 0, "sleeping": 0, "vip": 0}
    for r in rows:
        seg = segment_of(r, s)
        vip = bool(r["total"]) and r["total"] >= vip_min and r["orders"] >= 2
        counts[seg] += 1
        counts["vip"] += vip
        if segment and segment != "all" and not (segment == seg or (segment == "vip" and vip)):
            continue
        if q and q.lower() not in f"{r['phone']} {r['name'] or ''}".lower():
            continue
        out.append(dict(r, segment=seg, vip=vip))
    fav = _favorites_all()
    for c in out:
        c["favorites"] = [f"{n} ×{k}" for n, k in fav.get(c["phone"], [])]
    if sort == "orders":
        out.sort(key=lambda c: (-c["orders"], -c["total"]))
    elif sort == "total":
        out.sort(key=lambda c: -c["total"])
    return {"customers": out[:1000], "counts": counts}


def customer_save(d: dict):
    c = customer(d.get("phone", ""), create=True, name=d.get("name", ""), source=d.get("source") or "вручную")
    if not c:
        raise ValueError("Неверный номер телефона")
    _run("UPDATE customers SET name = ?, note = ? WHERE id = ?", ((d.get("name") or c["name"] or "")[:60], (d.get("note") or "")[:200], c["id"]))


def import_whatsapp() -> int:
    n = 0
    for r in _run("SELECT phone, MAX(name) AS name FROM wa_messages WHERE direction = 'in' GROUP BY phone", fetch="all"):
        if norm_phone(r["phone"]) and not _run("SELECT id FROM customers WHERE phone = ?", (norm_phone(r["phone"]),), fetch="one"):
            customer(r["phone"], create=True, name=r["name"] or "", source="WhatsApp")
            n += 1
    return n


def import_phones(text: str) -> int:
    """Вставка списка: «Имя 8 777 123 45 67» по строке."""
    n = 0
    for line in (text or "").splitlines():
        m = re.search(r"(\+?\d[\d\s\-\(\)]{8,}\d)", line)
        if not m:
            continue
        name = (line[:m.start()] + line[m.end():]).strip(" ,;:-\t")
        if norm_phone(m.group(1)) and not _run("SELECT id FROM customers WHERE phone = ?", (norm_phone(m.group(1)),), fetch="one"):
            customer(m.group(1), create=True, name=name, source="импорт")
            n += 1
    return n


# ---------- меню и расчёт заказа ----------
def public_menu() -> dict:
    items = [dict(id=r["id"], name=r["name"], price=r["price"], category=r["category"] or "Меню", description=r["description"] or "")
             for r in memory.list_menu() if r["price"]]
    s = settings()
    return {"items": items, "points": memory.points(), "accept": s["accept"], "delivery_fee": s["delivery_fee"], "min_order": s["min_order"],
            "free_delivery_from": s["free_delivery_from"], "bonus_max_pct": s["bonus_max_pct"], "bonus_pct": s["bonus_pct"], "hello": s["hello"], "phone": s["phone"]}


def _promo(code: str):
    if not code:
        return None
    t = local_now().date().isoformat()
    p = _run("SELECT * FROM promos WHERE UPPER(code) = UPPER(?) AND active = 1", (code.strip(),), fetch="one")
    if not p or (p["date_from"] and t < p["date_from"]) or (p["date_to"] and t > p["date_to"]):
        return None
    return p


def quote(d: dict) -> dict:
    s = settings()
    menu = {r["id"]: r for r in memory.list_menu()}
    lines, sub = [], 0.0
    for it in d.get("items") or []:
        m = menu.get(int(it.get("id") or 0))
        q = max(0, min(50, int(it.get("qty") or 0)))
        if m and m["price"] and q:
            lines.append({"id": m["id"], "name": m["name"], "price": m["price"], "qty": q})
            sub += m["price"] * q
    promo, disc, msg = _promo(d.get("promo") or ""), 0.0, ""
    if d.get("promo") and not promo:
        msg = "Промокод не найден или истёк"
    elif promo and promo["min_sum"] and sub < promo["min_sum"]:
        msg, promo = f"Промокод действует от {promo['min_sum']:.0f} ₸", None
    if promo:
        disc = round(sub * promo["value"] / 100) if promo["kind"] == "pct" else min(sub, promo["value"])
    delivery = 0.0
    if d.get("mode") == "delivery":
        delivery = 0.0 if s["free_delivery_from"] and sub - disc >= s["free_delivery_from"] else float(s["delivery_fee"] or 0)
    c = customer(d.get("phone") or "")
    have = c["bonus"] if c else 0
    bonus = min(have, round((sub - disc) * s["bonus_max_pct"] / 100)) if d.get("use_bonus") else 0
    total = max(0, sub - disc - bonus + delivery)
    return {"lines": lines, "subtotal": sub, "discount": disc, "delivery": delivery, "bonus_have": have, "bonus_used": bonus, "total": total,
            "promo": promo["code"] if promo else "", "promo_msg": msg, "earn": round(total * s["bonus_pct"] / 100)}


def create_order(d: dict) -> dict:
    s = settings()
    if not s["accept"]:
        raise ValueError("Сейчас онлайн-заказы не принимаются")
    phone = norm_phone(d.get("phone") or "")
    if not phone:
        raise ValueError("Введите номер телефона")
    if (d.get("point") or "") not in memory.points():
        raise ValueError("Выберите точку")
    if d.get("mode") == "delivery" and len((d.get("address") or "").strip()) < 5:
        raise ValueError("Введите адрес доставки")
    q = quote(d)
    if not q["lines"]:
        raise ValueError("Корзина пуста")
    if s["min_order"] and q["subtotal"] < s["min_order"]:
        raise ValueError(f"Минимальный заказ — {s['min_order']:.0f} ₸")
    customer(phone, create=True, name=d.get("name") or "", source="онлайн-заказ")
    if (d.get("name") or "").strip():
        set_name(phone, d["name"])
    tok, now = secrets.token_urlsafe(8), _now()
    _run("INSERT INTO web_orders(token, created, updated, point, mode, name, phone, address, items, subtotal, discount, delivery, bonus_used, total, promo, pay, comment, status, bonus_earned) "
         "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'new', 0)",
         (tok, now, now, d["point"], "delivery" if d.get("mode") == "delivery" else "pickup", (d.get("name") or "")[:60], phone, (d.get("address") or "")[:200],
          json.dumps(q["lines"], ensure_ascii=False), q["subtotal"], q["discount"], q["delivery"], q["bonus_used"], q["total"], q["promo"],
          "cash" if d.get("pay") == "cash" else "kaspi", (d.get("comment") or "")[:300]))
    oid = _run("SELECT id FROM web_orders WHERE token = ?", (tok,), fetch="one")["id"]
    if q["bonus_used"]:
        _bonus(phone, -q["bonus_used"], "оплата заказа", oid)
    if q["promo"]:
        _run("UPDATE promos SET uses = uses + 1 WHERE UPPER(code) = UPPER(?)", (q["promo"],))
    return {"id": oid, "token": tok, "total": q["total"]}


def _order_out(r):
    return dict(r, items=json.loads(r["items"] or "[]"))


def order_public(oid: int, token: str):
    r = _run("SELECT * FROM web_orders WHERE id = ? AND token = ?", (oid, token), fetch="one")
    if not r:
        return None
    o = _order_out(r)
    return {k: o[k] for k in ("id", "status", "point", "mode", "items", "subtotal", "discount", "delivery", "bonus_used", "total", "created", "pay", "bonus_earned")}


def orders(point: str = "", active: bool = False, days: int = 7) -> list:
    since = (local_now() - timedelta(days=days)).isoformat(timespec="seconds")
    q, a = "SELECT * FROM web_orders WHERE created >= ?", [since]
    if point:
        q += " AND point = ?"
        a.append(point)
    if active:
        q += " AND status NOT IN ('done', 'cancelled')"
    return [_order_out(r) for r in _run(q + " ORDER BY id DESC LIMIT 300", tuple(a), fetch="all")]


def set_status(oid: int, status: str):
    if status not in STATUSES:
        raise ValueError("Неизвестный статус")
    r = _run("SELECT * FROM web_orders WHERE id = ?", (oid,), fetch="one")
    if not r:
        raise ValueError("Заказ не найден")
    if r["status"] in ("done", "cancelled"):
        raise ValueError("Заказ уже закрыт")
    _run("UPDATE web_orders SET status = ?, updated = ? WHERE id = ?", (status, _now(), oid))
    if status == "done":
        earn = round(r["total"] * settings()["bonus_pct"] / 100)
        _run("UPDATE web_orders SET bonus_earned = ? WHERE id = ?", (earn, oid))
        _run("UPDATE customers SET orders = orders + 1, total = total + ?, last_order = ?, first_order = COALESCE(first_order, ?) WHERE phone = ?",
             (r["total"], _now(), _now(), r["phone"]))
        _bonus(r["phone"], earn, "начислено за заказ", oid)
    if status == "cancelled" and r["bonus_used"]:
        _bonus(r["phone"], r["bonus_used"], "возврат бонусов (отмена)", oid)


def cashier_bonus(d: dict) -> dict:
    """На кассе: покупка не онлайн — начислить бонусы с чека и/или списать бонусы."""
    c = customer(d.get("phone") or "", create=True, name=d.get("name") or "", source="касса")
    if not c:
        raise ValueError("Неверный номер телефона")
    amount, redeem = float(d.get("amount") or 0), float(d.get("redeem") or 0)
    if redeem > c["bonus"]:
        raise ValueError(f"У клиента только {c['bonus']:.0f} бонусов")
    if redeem:
        _bonus(c["phone"], -redeem, "списано на кассе")
    earn = 0
    if amount > 0:
        earn = round((amount - redeem) * settings()["bonus_pct"] / 100)
        _run("UPDATE customers SET orders = orders + 1, total = total + ?, last_order = ?, first_order = COALESCE(first_order, ?) WHERE phone = ?",
             (amount - redeem, _now(), _now(), c["phone"]))
        _bonus(c["phone"], earn, "покупка на кассе")
    c = customer(c["phone"])
    return {"phone": c["phone"], "name": c["name"], "bonus": c["bonus"], "earned": earn}


# ---------- промокоды ----------
def promos() -> list:
    return _run("SELECT * FROM promos ORDER BY active DESC, id DESC", fetch="all")


def promo_save(d: dict, pid: int = 0):
    code = re.sub(r"\s", "", (d.get("code") or "")).upper()[:20]
    if len(code) < 3:
        raise ValueError("Промокод — минимум 3 символа")
    kind = "fix" if d.get("kind") == "fix" else "pct"
    value = float(d.get("value") or 0)
    if value <= 0 or (kind == "pct" and value > 90):
        raise ValueError("Неверная скидка")
    vals = (code, kind, value, float(d.get("min_sum") or 0) or None, d.get("date_from") or None, d.get("date_to") or None, 1 if d.get("active", True) else 0, (d.get("note") or "")[:100])
    if pid:
        _run("UPDATE promos SET code = ?, kind = ?, value = ?, min_sum = ?, date_from = ?, date_to = ?, active = ?, note = ? WHERE id = ?", vals + (pid,))
    else:
        if _run("SELECT id FROM promos WHERE UPPER(code) = ?", (code,), fetch="one"):
            raise ValueError("Такой промокод уже есть")
        _run("INSERT INTO promos(code, kind, value, min_sum, date_from, date_to, active, note, uses) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0)", vals)


def promo_delete(pid: int):
    _run("DELETE FROM promos WHERE id = ?", (pid,))


# ---------- отзывы ----------
def review_add(d: dict) -> dict:
    rating = int(d.get("rating") or 0)
    if not 1 <= rating <= 5:
        raise ValueError("Поставьте оценку")
    point = d.get("point") if d.get("point") in memory.points() else ""
    phone = norm_phone(d.get("phone") or "")
    oid = int(d.get("order_id") or 0) or None
    if oid and d.get("token"):
        o = _run("SELECT * FROM web_orders WHERE id = ? AND token = ?", (oid, d["token"]), fetch="one")
        if o:
            point, phone = point or o["point"], phone or o["phone"]
    _run("INSERT INTO reviews(created, point, order_id, phone, rating, comment, handled) VALUES (?, ?, ?, ?, ?, ?, ?)",
         (_now(), point, oid, phone, rating, (d.get("comment") or "")[:600], 1 if rating >= 4 else 0))
    if phone:
        customer(phone, create=True, source="отзыв")
    s = settings()
    return {"ok": True, "ask_public": rating >= 4, "gis": s["gis_link"], "google": s["google_link"]}


def reviews(days: int = 60) -> dict:
    since = (local_now() - timedelta(days=days)).isoformat(timespec="seconds")
    rows = _run("SELECT * FROM reviews WHERE created >= ? ORDER BY id DESC", (since,), fetch="all")
    by = {}
    for r in rows:
        x = by.setdefault(r["point"] or "", {"n": 0, "sum": 0})
        x["n"] += 1
        x["sum"] += r["rating"]
    return {"reviews": rows, "by_point": {p: {"n": v["n"], "avg": v["sum"] / v["n"]} for p, v in by.items()},
            "bad_open": sum(1 for r in rows if r["rating"] <= 3 and not r["handled"])}


def review_handle(rid: int):
    _run("UPDATE reviews SET handled = 1 WHERE id = ?", (rid,))


# ---------- сводка ----------
def summary() -> dict:
    t = local_now().date().isoformat()
    today = _run("SELECT COUNT(*) AS n, COALESCE(SUM(total), 0) AS s FROM web_orders WHERE created >= ? AND status <> 'cancelled'", (t,), fetch="one")
    active = _run("SELECT COUNT(*) AS n FROM web_orders WHERE status NOT IN ('done', 'cancelled')", fetch="one")["n"]
    c = customers_list()["counts"]
    return {"orders_today": today["n"], "sum_today": today["s"], "active": active, "customers": c, "bad_reviews": reviews()["bad_open"]}


def crm_context() -> str:
    try:
        s = summary()
    except Exception:
        return ""
    c = s["customers"]
    if not c["all"]:
        return ""
    return (f"\nКЛИЕНТЫ: всего {c['all']}, новые {c['new']}, постоянные {c['regular']}, уснувшие {c['sleeping']}, VIP {c['vip']}. "
            f"Онлайн-заказов сегодня {s['orders_today']} на {s['sum_today']:.0f} ₸. Необработанных плохих отзывов: {s['bad_reviews']}.")
