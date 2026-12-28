"""Контроль склада: что везти, вопросы об остатках, приёмка на точке, недостача в тенге, утренние напоминание и сводка."""
import json
import math
import re
from datetime import date, timedelta

import inventory as inv
import memory
import stockroom
import supply
from memory import _now, _run, local_now
from invoices import _tx

SPECIAL = ("очистка остатка", "стартовый остаток")      # такие пересчёты — настройка учёта, а не недостача
_f = supply._q


def init():
    _run("CREATE TABLE IF NOT EXISTS ship_ok (ref TEXT NOT NULL, item_id INTEGER NOT NULL, acc TEXT NOT NULL, at TEXT, PRIMARY KEY (ref, item_id))")


def short(p: str) -> str:
    return "Склад" if p == inv.WAREHOUSE else re.sub(r"\s*food\s*house", "", p, flags=re.I)


def sg(v, u):
    return ("−" if v < 0 else "") + _f(abs(v), u)


def money(v) -> str:
    return f"{round(v):,}".replace(",", " ") + " ₸"


def _today() -> str:
    return local_now().date().isoformat()


def counted(day: str) -> set:
    """Точки, которые в этот день прислали остатки."""
    return {r["loc"] for r in _run("SELECT DISTINCT loc, note FROM inv_moves WHERE kind = 'count' AND day = ?", (day,), fetch="all") if (r["note"] or "") not in SPECIAL}


# ---------- что везти ----------
def plan() -> tuple:
    """(текст, ops): сколько не хватает каждой точке до нормы, но не больше, чем есть на складе."""
    st, _ = stockroom.live()
    lim, its = stockroom.limits(), sorted(inv.items(), key=lambda i: i["name"].lower())
    free = {i["id"]: max(0.0, st.get(i["id"], {}).get(inv.WAREHOUSE, 0)) for i in its}
    txt, ops, late = [], [], []
    came = counted(_today())
    for p in memory.points():
        rows, lines, none = [], [], []
        for i in its:
            n, q = (lim.get((i["id"], p)) or {}).get("norm"), st.get(i["id"], {}).get(p)
            if not n or q is None:
                continue
            step = 1 if i["unit"] == "pcs" else 100
            need = math.ceil(max(0.0, n - max(0.0, q)) / step - 1e-9) * step
            if need <= 0:
                continue
            give = min(need, math.floor(free[i["id"]] / step + 1e-9) * step)
            if give <= 0:
                none.append(i["name"])
                continue
            free[i["id"]] -= give
            lines.append({"id": i["id"], "qty": give})
            rows.append(f"• {i['name']}: *{_f(give, i['unit'])}*" + (f" (нужно {_f(need, i['unit'])}, на складе больше нет)" if give < need else ""))
        if p not in came:
            late.append(short(p))
        t = f"🚚 *{short(p)}*\n" + ("\n".join(rows) if rows else "Всего хватает.")
        if none:
            t += "\nНет на складе:\n" + "\n".join(f"🔴 {n}" for n in none)
        txt.append(t)
        if lines:
            ops.append({"type": "ship", "place": p, "lines": lines, "unclear": []})
    head = "*Что везти до нормы*" + (f"\n⚠️ Сегодня без остатков: {', '.join(late)}. По ним считаю по продажам." if late else "")
    tail = "\n\nОтвезли? Напишите «отгрузил всё» или «отгрузил всё, кроме лаваша». Я ничего ещё не списал." if ops else ""
    return head + "\n\n" + "\n\n".join(txt) + tail, ops


# ---------- вопросы ----------
def answer(ids: list, place) -> str:
    t = _today()
    o = stockroom.overview(t, t)
    its = {i["id"]: i for i in o["items"]}
    places = [place] if place in o["places"] else o["places"]
    out = []
    for iid in [i for i in ids if i in its][:12]:
        i, r = its[iid], []
        for p in places:
            c = o["cells"][p][iid]
            if c["qty"] is None:
                r.append(f"⚪ {short(p)}: учёта ещё не было")
            else:
                d = "" if c["days"] is None or c["qty"] <= 0 else f", хватит на {'60+' if c['days'] >= 60 else c['days']} дн"
                r.append(f"{mark(c['qty'], c['min'], c['norm'], c['days'])} {short(p)}: {sg(c['qty'], i['unit'])}{d}" + (f", сегодня ушло {_f(c['used'], i['unit'])}" if c["used"] else ""))
        out.append(f"*{i['name']}*\n" + "\n".join(r))
    return "\n\n".join(out)


def mark(q, mn, norm=None, days=None) -> str:
    """🔴 нет, 🟡 мало, 🟢 в норме. Норма не задана — смотрим, хватит ли на два дня продаж; нет и продаж — ⚪."""
    if q <= 1e-6:
        return "🔴"
    if mn or norm:
        return "🟡" if q < (mn or norm / 3) else "🟢"
    return "⚪" if days is None else "🟡" if days < 2 else "🟢"


def low(place=None, full: bool = False, top: int = 0) -> str:
    """Товары по местам, каждый с новой строки: сначала красные, потом жёлтые; зелёные — списком (full) или числом."""
    t = _today()
    o = stockroom.overview(t, t)
    out = []
    for p in [place] if place in o["places"] else o["places"]:
        g = {"🔴": [], "🟡": [], "🟢": [], "⚪": []}
        for i in o["items"]:
            x = o["cells"][p][i["id"]]
            if x["qty"] is None or (x["qty"] == 0 and not (x["min"] or x["norm"] or x["days"] is not None)):
                continue                              # этого товара здесь и не держат
            m = mark(x["qty"], x["min"], x["norm"], x["days"])
            g[m].append(f"{m} {i['name']}: " + ("нет" if x["qty"] == 0 else sg(x["qty"], i["unit"])))
        rows = g["🔴"] + g["🟡"]
        rest = len(rows) - top if top and len(rows) > top else 0
        rows = (rows[:top] if rest else rows) + ([f"…и ещё {rest}"] if rest else [])
        if g["🟢"]:
            rows += g["🟢"] if full else [f"🟢 В норме: {len(g['🟢'])}"]
        if g["⚪"]:
            rows += g["⚪"] if full else [f"⚪ Норма не задана: {len(g['⚪'])}"]
        out.append(f"*{short(p)}*\n" + ("\n".join(rows) if rows else "учёта ещё не было"))
    return "\n\n".join(out)


def stock(place=None) -> str:
    return "*Остатки сейчас*\n🔴 нет  🟡 мало  🟢 норма  ⚪ норма не задана\n\n" + low(place, True)


def place_of(word: str):
    """«28а», «13», «озен», «склад» → точное место."""
    w = word.strip().lower()
    return next((p for p in inv.locations() if w and (short(p).lower().startswith(w))), None)


# ---------- недостача ----------
def losses(a: str, b: str) -> dict:
    """{точка: [(название, кол-во, единица, сумма или None)]}. Плюсы и минусы пересчётов за период складываются, поэтому ошибка подсчёта гасится.
    Самый первый пересчёт продукта не считается: он исправляет старый учёт, а не показывает пропажу."""
    its, cost = {i["id"]: i for i in inv.items()}, inv.unit_costs()
    seen, net = set(), {}
    for r in _run("SELECT day, item_id, loc, qty, note FROM inv_moves WHERE kind = 'count' AND day <= ? ORDER BY day, id", (b,), fetch="all"):
        k = (r["loc"], r["item_id"])
        first = k not in seen
        seen.add(k)
        if not first and r["day"] >= a and (r["note"] or "") not in SPECIAL:
            net[k] = net.get(k, 0) + r["qty"]
    for r in _run("SELECT item_id, loc, qty FROM inv_moves WHERE kind = 'writeoff' AND note = 'недовоз' AND day >= ? AND day <= ?", (a, b), fetch="all"):
        k = (r["loc"], r["item_id"])
        net[k] = net.get(k, 0) + r["qty"]
    out = {}
    for (loc, iid), q in net.items():
        it = its.get(iid)
        if not it or q > -(1 if it["unit"] == "pcs" else 100):
            continue
        out.setdefault(loc, []).append((it["name"], -q, it["unit"], -q * cost[iid] if cost.get(iid) else None))
    for v in out.values():
        v.sort(key=lambda x: (x[3] is None, -(x[3] or 0), -x[1]))
    return out


def _loss_text(ls: dict, top: int) -> str:
    out = []
    for p in inv.locations():
        v = ls.get(p)
        if not v:
            continue
        s = sum(x[3] or 0 for x in v)
        free = sum(1 for x in v if x[3] is None)
        out.append(f"*{short(p)}*" + (f": {money(s)}" if s else "") + "\n" + "\n".join(f"• {n}: −{_f(q, u)}" + (f" ({money(m)})" if m else "") for n, q, u, m in v[:top])
                   + (f"\n…и ещё {len(v) - top}" if len(v) > top else "") + (f"\nБез цены: {free}, в сумму не вошли" if free and s else ""))
    return "\n\n".join(out)


def week(end: date | None = None) -> str:
    b = end or local_now().date()
    a = b - timedelta(days=6)
    ls = losses(a.isoformat(), b.isoformat())
    h = f"📉 *Недостача за 7 дней* ({a.day:02}.{a.month:02}–{b.day:02}.{b.month:02})\n"
    if not ls:
        return h + "Недостачи не видно. Считаю её со второго пересчёта продукта: первый только исправляет учёт."
    return h + "\n" + _loss_text(ls, 8)


def summary() -> str:
    d = local_now().date()
    came = counted(d.isoformat())
    t = f"☀️ *Сводка · {supply.DAYS[d.weekday()]}, {d.day} {supply.MONTHS[d.month - 1]}*\n\nОстатки: " + ", ".join(short(p) + (" ✅" if p in came else " ❌ нет") for p in memory.points())
    ls = losses(d.isoformat(), d.isoformat())
    if ls:
        t += "\n\n*Не хватает по сегодняшнему пересчёту*\n" + _loss_text(ls, 5)
    t += "\n\n*Чего нет и чего мало*\n\n" + low(top=15)
    late = not_accepted()
    if late:
        t += "\n\nНе подтвердили приёмку: " + ", ".join(late)
    return t + "\n\nВсе товары: «остатки 28а». Список для отгрузки: «что везти»."


# ---------- приёмка ----------
def shipped(place: str, days: int = 2) -> dict:
    """{продукт: [отгрузки, которые точка ещё не подтвердила]}"""
    a = (local_now().date() - timedelta(days=days - 1)).isoformat()
    out = {}
    for r in _run("SELECT m.id, m.day, m.ref, m.item_id, m.qty FROM inv_moves m LEFT JOIN ship_ok k ON k.ref = m.ref AND k.item_id = m.item_id "
                  "WHERE m.kind = 'ship_in' AND m.loc = ? AND m.day >= ? AND m.ref LIKE ? AND k.ref IS NULL ORDER BY m.id", (place, a, "ship-%"), fetch="all"):
        out.setdefault(r["item_id"], []).append(r)
    return out


def not_accepted() -> list:
    """Точки, где отгрузка со вчера не подтверждена. Молчим, пока приёмкой ни разу не пользовались."""
    if not _run("SELECT 1 AS x FROM ship_ok LIMIT 1", fetch="one"):
        return []
    t = _today()
    return [short(p) for p in memory.points() if any(r["day"] < t for v in shipped(p).values() for r in v)]


def accept(op: dict) -> tuple:
    """Точка пересчитала привезённое: недовоз списывается с точки, лишнее дописывается отгрузкой."""
    p, its, cost = op["place"], {i["id"]: i for i in inv.items()}, inv.unit_costs()
    wait, got = shipped(p), {x["id"]: x["qty"] for x in op["lines"]}
    bad = [f"❓ {its[i]['name']}: отгрузки на {short(p)} за два дня не было" for i in got if i not in wait]
    if not wait or not (op.get("all") or any(i in wait for i in got)):
        return f"⚠️ *Приёмка · {short(p)}*: подтверждать нечего, отгрузок за два дня нет." if not bad else "⚠️ *Приёмка*\n" + "\n".join(bad), []
    take = {i: v for i, v in wait.items() if i in got or op.get("all")}
    ref, now, today = inv._ref("acc"), _now(), _today()
    last = {}
    for r in _run("SELECT item_id, MAX(id) AS m FROM inv_moves WHERE kind = 'count' AND loc = ? GROUP BY item_id", (p,), fetch="all"):
        last[r["item_id"]] = r["m"]
    rows, moves = [], []
    for i, v in take.items():
        sent, u = sum(r["qty"] for r in v), its[i]["unit"]
        have = got.get(i, sent)
        d = have - sent
        if abs(d) < (0.5 if u == "pcs" else 50):
            continue
        c = f" ({money(-d * cost[i])})" if d < 0 and cost.get(i) else ""
        fixed = last.get(i, 0) > max(r["id"] for r in v)      # точку уже пересчитали после отгрузки — остаток верный
        rows.append(f"• {its[i]['name']}: отправили {_f(sent, u)}, приняли {_f(have, u)}, " + ("*не хватает " if d < 0 else "*больше на ") + f"{_f(abs(d), u)}*{c}")
        if not fixed:
            moves += [(i, p, d, "writeoff", None, None)] if d < 0 else [(i, inv.WAREHOUSE, -d, "ship_out", None, None), (i, p, d, "ship_in", None, None)]

    def work(q):
        for i, v in take.items():
            for r in v:
                q("INSERT INTO ship_ok(ref, item_id, acc, at) VALUES (?, ?, ?, ?)", (r["ref"], i, ref, now))
        if moves:
            stockroom._ins(q, moves, today, "", ref, "недовоз", now)
    _tx(work)
    t = f"{'⚠️' if rows else '✅'} *Приёмка · {short(p)}*\n" + ("\n".join(rows) if rows else f"Всё сошлось, позиций: {len(take)}.")
    left = len(wait) - len(take)
    return t + (f"\nЕщё не подтверждено позиций: {left}" if left else "") + ("\n" + "\n".join(bad) if bad else ""), [ref]


# ---------- цены ----------
def price_note(old, new, unit: str) -> tuple:
    """(пометка к строке, годится ли цена для записи)."""
    if not new:
        return "", False
    per = {"g": "кг", "ml": "л", "pcs": "шт"}[unit]
    if old and not 1 / 3 < new / old < 3:
        return f"\n   ❓ цена {money(new)}/{per}, а была {money(old)}. Не записал, проверьте", False
    if old and abs(new / old - 1) >= 0.03:
        up = new > old
        return f"\n   {'📈' if up else '📉'} цена {money(new)}/{per}, была {money(old)} ({'+' if up else '−'}{abs(new / old - 1) * 100:.0f}%)", True
    return "", True


def invoice_prices(before: dict, lines: list) -> str:
    """Что подорожало в накладной, сохранённой в «Закупе»."""
    its = {i["name"].strip().lower(): i for i in inv.items()}
    out = []
    for ln in lines:
        it = its.get(ln["name"].strip().lower()) or next((i for i in its.values() if i["id"] == ln.get("item_id")), None)
        old = before.get(it["id"]) if it else None
        if old and it["price"] and abs(it["price"] / old - 1) >= 0.03:
            ch = it["price"] / old - 1
            out.append(f"{'📈' if ch > 0 else '📉'} {it['name']}: было {money(old)}, стало {money(it['price'])} ({'+' if ch > 0 else '−'}{abs(ch) * 100:.0f}%)")
    return "\n".join(out)


# ---------- расписание ----------
def conf() -> dict:
    g = memory.get_setting
    return {"on": g("watch_on", "1") == "1", "remind": int(g("watch_remind", "10")), "summary": int(g("watch_summary", "11"))}


def set_conf(d: dict):
    r, s = int(d.get("remind", 10)), int(d.get("summary", 11))
    if not (0 <= r <= 23 and 0 <= s <= 23):
        raise ValueError("Проверьте время")
    for k, v in (("watch_on", "1" if d.get("on") else ""), ("watch_remind", str(r)), ("watch_summary", str(s))):
        memory.set_setting(k, v)


def due() -> list:
    """Что пора отправить сегодня: [(ключ, функция)]. После назначенного часа пробуем ещё два часа."""
    c, now = conf(), local_now()
    if not c["on"]:
        return []
    out = []
    if c["remind"] <= now.hour < c["remind"] + 2:
        out.append(("remind", _remind))
    if c["summary"] <= now.hour < c["summary"] + 2:
        out.append(("summary", summary))
        if now.weekday() == 0:
            out.append(("week", lambda: week(now.date() - timedelta(days=1))))
    return out


def _remind() -> str:
    came = counted(_today())
    late = [short(p) for p in memory.points() if p not in came]
    return f"⏰ Сегодня нет остатков: *{', '.join(late)}*.\nПерешлите сюда сообщения кассиров, например «13 остаток: курица 5 кг, лаваш 40»." if late else ""


def tick(chat: str):
    for name, make in due():
        k = f"watch:{name}:{_today()}"
        if not _run("INSERT INTO settings(k, v) VALUES (?, ?) ON CONFLICT DO NOTHING RETURNING k", (k, _now()), fetch="one"):
            continue                              # сегодня уже отправлено
        try:
            text = make()
            if text:
                supply._send(chat, text)
        except supply.Unsure:
            pass
        except Exception:
            _run("DELETE FROM settings WHERE k = ?", (k,))
            raise
