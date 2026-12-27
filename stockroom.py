"""Склад, ингредиенты и техкарты: данные для трёх разделов сайта.

Остаток точки = движения (inv_moves) − продажи, которые ещё не записаны движениями (сегодняшние).
Инвентаризация хранит факт (fact): движение «count» — это разница между фактом и расчётом в тот момент.
"""
import json
from datetime import date, datetime, timedelta
from difflib import SequenceMatcher

import inventory as inv
import memory
import paloma
from invoices import _tx
from memory import _now, _run, local_now

COUNTS = ("count", "import")
KINDS = {"receipt": "in", "writeoff": "writeoff", "count": "count"}


def init():
    add = "ADD COLUMN IF NOT EXISTS" if memory.USE_PG else "ADD COLUMN"
    for sql in (f"ALTER TABLE inv_moves {add} fact REAL",
                f"ALTER TABLE inv_items {add} pack REAL",        # сколько в одной упаковке, в базовых единицах
                f"ALTER TABLE inv_items {add} buy TEXT NOT NULL DEFAULT 'norm'",       # закуп: 'norm' — до нормы, 'sales' — сколько ушло вчера
                f"ALTER TABLE inv_items {add} wa INTEGER NOT NULL DEFAULT 1"):         # попадает ли в список для WhatsApp
        try:
            _run(sql)
        except Exception:
            pass
    _run("CREATE TABLE IF NOT EXISTS inv_limits (item_id INTEGER NOT NULL, loc TEXT NOT NULL, min_qty REAL, norm REAL, PRIMARY KEY (item_id, loc))")
    _run("CREATE INDEX IF NOT EXISTS inv_moves_item ON inv_moves(item_id, loc, day)")
    if not memory.get_setting("inv_limits_v1", ""):      # норма склада раньше лежала в карточке продукта
        for r in _run("SELECT id, norm FROM inv_items WHERE norm IS NOT NULL", fetch="all"):
            _run("DELETE FROM inv_limits WHERE item_id = ? AND loc = ?", (r["id"], inv.WAREHOUSE))
            _run("INSERT INTO inv_limits(item_id, loc, norm) VALUES (?, ?, ?)", (r["id"], inv.WAREHOUSE, r["norm"]))
        memory.set_setting("inv_limits_v1", _now())
    if not memory.get_setting("inv_packs_v1", ""):       # упаковки со слов владельца, дальше меняются в «Ингредиентах»
        for name, pack in (("Картофель фри (заморозка)", 2500), ("кетчуп", 5000), ("горчица", 700), ("дрож", 1000), ("майонез", 9700), ("Масло фритюрное", 10000),
                           ("мука", 25000), ("Наггетсы (заморозка)", 1500), ("острый перчик", 20000), ("сырный соус штучный", 125), ("ломтик сыр", 90), ("Сосиска", 18), ("Твистер", 12)):
            _run("UPDATE inv_items SET pack = ? WHERE name = ? AND pack IS NULL", (pack, name))
        if _run("SELECT 1 AS x FROM inv_items LIMIT 1", fetch="one"):
            memory.set_setting("inv_packs_v1", _now())
    if not memory.get_setting("inv_strips_v1", "") and _run("SELECT 1 AS x FROM inv_items LIMIT 1", fetch="one"):
        # цех со слов владельца: 10 стрипсов = 3,2 кг филе. Раньше блюдо списывало и стрипсы, и филе — теперь филе спишет цех
        ids = {i["name"].lower(): i["id"] for i in inv.items()}
        st, fl = ids.get("стрипсы (заморозка)"), ids.get("филье")
        if st and fl:
            _run("UPDATE inv_items SET pack = 320 WHERE id = ? AND pack IS NULL", (st,))
            if not any(r["item_id"] == st for r in inv.recipes()):
                inv.recipe_save({"item_id": st, "out_qty": 3.2, "out_unit": "kg", "ingredients": [{"item_id": fl, "qty": 3.2, "unit": "kg"}]})
            for c in inv.dishes():
                g = {x["item_id"]: x["qty"] for x in c["ingredients"]}
                if g.get(st) == 320 and g.get(fl) == 320:
                    _run("UPDATE dish_cards SET ingredients = ? WHERE id = ?", (json.dumps([x for x in c["ingredients"] if x["item_id"] != fl]), c["id"]))
        memory.set_setting("inv_strips_v1", _now())
    # старые пересчёты без факта: факт = сумма движений на тот момент
    _run("UPDATE inv_moves SET fact = (SELECT COALESCE(SUM(p.qty), 0) FROM inv_moves p WHERE p.item_id = inv_moves.item_id AND p.loc = inv_moves.loc AND p.id <= inv_moves.id) "
         "WHERE kind IN ('count', 'import') AND fact IS NULL")


# ---------- продажи → расход продуктов ----------
def _cards():
    al = inv.dish_aliases()
    return {inv.dish_key(d["dish"], al): d for d in inv.dishes()}, al


def _need(sold: dict, cards: dict, al: dict) -> dict:
    """{точка: {блюдо: {qty}}} → {точка: {продукт: сколько ушло}}"""
    out = {}
    for point, ds in (sold or {}).items():
        n = out.setdefault(point, {})
        for dish, v in ds.items():
            c = cards.get(inv.dish_key(dish, al))
            for g in (c["ingredients"] if c else []):
                n[g["item_id"]] = n.get(g["item_id"], 0) + g["qty"] * (v.get("qty") or 0)
    return out


def _sold(a: str, b: str) -> tuple:
    try:
        r = paloma.items_sold(a, b)
        return r.get("points") or {}, list(r.get("errors") or [])
    except Exception as e:
        return {}, [str(e)]


def _keys() -> set:
    return {r["k"] for r in _run("SELECT k FROM settings WHERE k LIKE ?", ("invsale:%",), fetch="all")}


def _open_days(point: str, first: str | None, keys: set, today: date) -> list:
    """Дни, продажи которых ещё не записаны движениями (обычно только сегодня)."""
    d = max(date.fromisoformat(first), today - timedelta(days=21)) if first else today
    out = []
    while d <= today:
        if f"invsale:{point}:{d.isoformat()}" not in keys:
            out.append(d.isoformat())
        d += timedelta(days=1)
    return out


def _firsts() -> dict:
    return {r["loc"]: r["d"] for r in _run("SELECT loc, MIN(day) AS d FROM inv_moves WHERE kind IN ('ship_in', 'count', 'import') GROUP BY loc", fetch="all")}


def live() -> tuple:
    """(остатки на сейчас {продукт: {место: кол-во}}, точки, по которым касса не ответила)."""
    today, pts = local_now().date(), memory.points()
    cards, al = _cards()
    if not cards or not paloma.connected():
        return inv.stock(), []
    keys, firsts = _keys(), _firsts()
    need = {d: _need(_sold(d, d)[0], cards, al) for d in sorted({d for p in pts for d in _open_days(p, firsts.get(p), keys, today)})}
    with inv._sync_lock:                       # чтобы день не попал дважды: и движением, и «вживую»
        st, keys = inv.stock(), _keys()
    silent, tills = set(), {paloma._point_name(a) for a in paloma.accounts()}
    for p in pts:
        for d in _open_days(p, firsts.get(p), keys, today):
            if p not in need.get(d, {}):
                if p in tills:
                    silent.add(p)
                continue
            for iid, q in need[d][p].items():
                row = st.setdefault(iid, {})
                row[p] = row.get(p, 0) - q
    return st, [p for p in pts if p in silent]


# ---------- обзор склада ----------
def _local(created) -> str:
    try:
        shift = timedelta(minutes=round((local_now() - datetime.now()).total_seconds() / 60))
        return (datetime.fromisoformat(created) + shift).isoformat(timespec="minutes")
    except Exception:
        return ""


def _after(m_day, m_id, c) -> bool:
    return m_day > c["day"] or (m_day == c["day"] and m_id > c["id"])


def limits() -> dict:
    return {(r["item_id"], r["loc"]): r for r in _run("SELECT * FROM inv_limits", fetch="all")}


def cells(st: dict) -> dict:
    """{место: {продукт: остаток и что было после последней инвентаризации}}; продаж склад не видит."""
    last = {}
    for r in _run("SELECT id, day, item_id, loc, fact, created FROM inv_moves WHERE kind IN ('count', 'import') ORDER BY day, id", fetch="all"):
        last[(r["item_id"], r["loc"])] = r
    out = {}

    def cell(iid, loc):
        return out.setdefault(loc, {}).setdefault(iid, {"qty": st.get(iid, {}).get(loc, 0), "fact": None, "at": None, "since": None, "inn": 0.0, "out": 0.0})
    for r in _run("SELECT item_id, loc, MIN(day) AS d, SUM(CASE WHEN qty > 0 THEN qty ELSE 0 END) AS p, SUM(CASE WHEN qty < 0 THEN -qty ELSE 0 END) AS n "
                  "FROM inv_moves WHERE kind NOT IN ('sale', 'count', 'import') GROUP BY item_id, loc", fetch="all"):
        if (r["item_id"], r["loc"]) not in last:
            cell(r["item_id"], r["loc"]).update(since=r["d"], inn=r["p"] or 0, out=r["n"] or 0)
    if last:
        for r in _run("SELECT id, day, item_id, loc, qty FROM inv_moves WHERE kind NOT IN ('sale', 'count', 'import') AND day >= ?",
                      (min(c["day"] for c in last.values()),), fetch="all"):
            c = last.get((r["item_id"], r["loc"]))
            if c and _after(r["day"], r["id"], c):
                x = cell(r["item_id"], r["loc"])
                x["inn" if r["qty"] > 0 else "out"] += abs(r["qty"])
    for (iid, loc), c in last.items():
        at = _local(c["created"])
        cell(iid, loc).update(fact=c["fact"] or 0, at=at if at[:10] == c["day"] else c["day"])
    for rows in out.values():
        for x in rows.values():
            x["sold"] = max(0.0, (x["fact"] or 0) + x["inn"] - x["out"] - x["qty"])
    return out


def overview(a: str, b: str, fresh: bool = False) -> dict:
    today = local_now().date()
    t, wk = today.isoformat(), ((today - timedelta(days=7)).isoformat(), (today - timedelta(days=1)).isoformat())
    if fresh:
        paloma.forget_sold()
    on = paloma.connected()
    cards, al = _cards()
    st, silent = live()
    sold, errs = _sold(a, b) if on else ({}, [])
    week = _need(_sold(*wk)[0], cards, al) if on else {}
    used, lim, cs = _need(sold, cards, al), limits(), cells(st)
    in_cards = {}
    for d in cards.values():
        for g in d["ingredients"]:
            in_cards[g["item_id"]] = in_cards.get(g["item_id"], 0) + 1
    items = [{"id": i["id"], "name": i["name"], "unit": i["unit"], "kind": i["kind"], "supplier": i["supplier"] or "", "buy": i["buy"] or "norm",
              "wa": bool(i["wa"]), "cards": in_cards.get(i["id"], 0), "price": i["price"], "pack": i["pack"]} for i in inv.items()]
    items.sort(key=lambda x: x["name"].lower())
    places = inv.locations()
    for loc in places:
        rows = cs.setdefault(loc, {})
        for i in items:
            iid, l = i["id"], lim.get((i["id"], loc)) or {}
            x = rows.get(iid)
            if x is None:
                x = rows[iid] = {"qty": None}
            x.update(min=l.get("min_qty"), norm=l.get("norm"), used=used.get(loc, {}).get(iid, 0))
            q = x["qty"]
            if q is not None and abs(q) < 1e-6:
                q = x["qty"] = 0
            x["status"] = "none" if q is None else "minus" if q < 0 else "low" if x["min"] and q < x["min"] else "ok"
            per = week.get(loc, {}).get(iid, 0) / 7
            x["days"] = None if q is None or not per else max(0, int(q / per))
    no = {}
    for p, ds in sold.items():
        for dish, v in ds.items():
            k = inv.dish_key(dish, al)
            if k not in cards and (v["qty"] or v["net"]):
                x = no.setdefault(k, {"dish": dish, "qty": 0.0, "net": 0.0, "by": {}})
                w = x["by"].setdefault(p, [0.0, 0.0])
                w[0] += v["qty"]; w[1] += v["net"]
                x["qty"] += v["qty"]; x["net"] += v["net"]
    ts = paloma.sold_at(t)
    return {"places": places, "warehouse": inv.WAREHOUSE, "points": memory.points(), "from": a, "to": b, "items": items, "cells": cs, "connected": on,
            "no_card": sorted(no.values(), key=lambda x: -x["net"]), "loaded": _local(datetime.fromtimestamp(ts).isoformat()) if ts else None,
            "silent": silent, "errors": errs, "suppliers": suppliers()}


def suppliers() -> list:
    names = {r["name"] for r in _run("SELECT name FROM inv_suppliers", fetch="all")}
    names |= {i["supplier"] for i in inv.items() if i["supplier"]}
    return sorted(names, key=str.lower)


# ---------- движения ----------
def absorb(q, iid: int, loc: str, day: str, qty: float, mid: int = 0):
    """Движение задним числом раньше инвентаризации остаток не меняет: факт в ней уже посчитан. Разницу забирает ближайшая инвентаризация."""
    rows = [dict(r) for r in q("SELECT id, day FROM inv_moves WHERE item_id = ? AND loc = ? AND kind IN ('count', 'import') AND day >= ? ORDER BY day, id",
                               (iid, loc, day)).fetchall()]
    for r in rows:
        if r["day"] > day or (mid and r["id"] > mid):
            q("UPDATE inv_moves SET qty = qty - ? WHERE id = ?", (qty, r["id"]))
            return


def _ins(q, rows: list, day, kind, ref, note="", now=None):
    """Записать движения одним запросом. rows = [(продукт, место, кол-во, вид или None, цена, факт)]"""
    past = day < local_now().date().isoformat()
    vals = []
    for iid, loc, qty, k, price, fact in rows:
        if past and (k or kind) not in COUNTS:
            absorb(q, iid, loc, day, qty)
        vals += [day, iid, loc, qty, k or kind, ref, note, price, fact, now or _now()]
    q("INSERT INTO inv_moves(day, item_id, loc, qty, kind, ref, note, price, fact, created) VALUES " + ", ".join(["(?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"] * len(rows)), vals)


def _num(v, name, zero=False):
    """Число из формы или None, если пусто."""
    if v is None or str(v).strip() == "":
        return None
    try:
        x = float(str(v).replace("\u00a0", "").replace(" ", "").replace(",", "."))
    except ValueError:
        raise ValueError(f"{name}: проверьте число")
    if not 0 <= x < 1e9 or (x == 0 and not zero):       # заодно отсекает NaN
        raise ValueError(f"{name}: проверьте число")
    return x


def _base(v, unit, it, zero=False):
    x = _num(v, it["name"], zero)
    if x is None:
        return None
    if inv.BASE.get(unit) != it["unit"]:
        raise ValueError(f"{it['name']}: единица не подходит")
    return x * inv.MULT[unit]


def _day(d) -> str:
    today = local_now().date().isoformat()
    day = str(d or today)[:10]
    try:
        date.fromisoformat(day)
    except ValueError:
        raise ValueError("Проверьте дату")
    if day > today:
        raise ValueError("Эта дата ещё не наступила")
    return day


def _count_rows(loc: str, facts: dict, st: dict) -> list:
    return [(iid, f - st.get(iid, {}).get(loc, 0), f) for iid, f in facts.items()]


def _live_for(loc: str) -> dict:
    st, silent = live()
    if loc in silent:      # без сегодняшних продаж расхождение вышло бы неверным
        raise ValueError("Касса сейчас не отвечает, поэтому инвентаризацию точки не посчитать. Попробуйте через минуту")
    return st


def made_of(lines: dict) -> dict:
    """{продукт цеха: {сырьё: сколько ушло}} по рецептам цеха, для добавленных на склад количеств."""
    rec = {r["item_id"]: r for r in inv.recipes()}
    return {i: {g["item_id"]: g["qty"] * x / rec[i]["out_qty"] for g in rec[i]["ingredients"]} for i, x in lines.items() if i in rec and rec[i]["out_qty"]}


def entry(d: dict) -> int:
    """Приход, списание или инвентаризация по одному месту.
    Приход на склад того, что делает цех (есть рецепт), сразу списывает сырьё. bought=True — это купили готовым."""
    kind, loc, its = KINDS.get(d.get("kind")), d.get("place"), {i["id"]: i for i in inv.items()}
    if not kind or loc not in inv.locations():
        raise ValueError("Выберите место")
    note = str(d.get("note") or "").strip()[:200]
    lines, prices = {}, {}
    for ln in d.get("lines") or []:
        it = its.get(int(ln.get("id") or 0))
        if not it:
            raise ValueError("Продукт не найден, обновите страницу")
        x = _base(ln.get("qty"), ln.get("unit"), it, zero=kind == "count")
        if x is not None:
            lines[it["id"]] = x
            prices[it["id"]] = _num(ln.get("price"), it["name"])
    if not lines:
        raise ValueError("Впишите количество хотя бы в одной строке")
    ref, now = inv._ref({"in": "in", "writeoff": "wo", "count": "cnt"}[kind]), _now()
    refs = [ref]
    if kind == "count":
        day, rows = _day(None), _count_rows(loc, lines, _live_for(loc))

        def work(q):
            _ins(q, [(iid, loc, delta, None, None, fact) for iid, delta, fact in rows], day, "count", ref, note, now)
    else:
        day = _day(d.get("day"))
        made = made_of(lines) if kind == "in" and loc == inv.WAREHOUSE and not d.get("bought") else {}
        k = "ship_in" if kind == "in" and loc != inv.WAREHOUSE else kind      # приход сразу на точку = отгрузка точке (для контроля)

        def work(q):
            pay = {iid: p for iid, p in prices.items() if p} if kind == "in" else {}
            for iid, p in pay.items():
                q("UPDATE inv_items SET price = ? WHERE id = ?", (p, iid))
            plain = [(iid, loc, x if kind == "in" else -x, None, pay.get(iid), None) for iid, x in lines.items() if iid not in made]
            if plain:
                _ins(q, plain, day, k, ref, note, now)
            for n, (iid, raw) in enumerate(made.items()):      # у каждого продукта цеха свой ref: удаляется вместе со своим сырьём
                _ins(q, [(iid, loc, lines[iid], "prod_in", None, None)] + [(g, loc, -x, "prod_out", None, None) for g, x in raw.items()], day, "", f"prod-{ref}-{n}", note, now)
        refs += [f"prod-{ref}-{n}" for n in range(len(made))]
        d["made"] = made
    _tx(work)
    d["refs"] = refs          # по ним запись можно отменить целиком
    return len(lines)


def transfer(d: dict) -> int:
    to, its = d.get("to"), {i["id"]: i for i in inv.items()}
    if to not in memory.points():
        raise ValueError("Выберите точку")
    day, note, lines = _day(d.get("day")), str(d.get("note") or "").strip()[:200], {}
    for ln in d.get("lines") or []:
        it = its.get(int(ln.get("id") or 0))
        if not it:
            raise ValueError("Продукт не найден, обновите страницу")
        x = _base(ln.get("qty"), ln.get("unit"), it)
        if x:
            lines[it["id"]] = x
    if not lines:
        raise ValueError("Впишите количество хотя бы в одной строке")
    ref, now = inv._ref("ship"), _now()

    def work(q):
        _ins(q, [r for iid, x in lines.items() for r in ((iid, inv.WAREHOUSE, -x, "ship_out", None, None), (iid, to, x, "ship_in", None, None))], day, "", ref, note, now)
    _tx(work)
    d["refs"] = [ref]
    return len(lines)


def clear(loc: str) -> int:
    """Обнулить место: инвентаризация с нулём по всем продуктам, где есть учёт."""
    if loc not in inv.locations():
        raise ValueError("Выберите место")
    st = _live_for(loc)
    facts = {iid: 0.0 for iid, x in cells(st).get(loc, {}).items() if abs(x["qty"]) > 1e-6}
    if not facts:
        raise ValueError("Здесь и так всё по нулям")
    rows, day, ref, now = _count_rows(loc, facts, st), _day(None), inv._ref("cnt"), _now()

    def work(q):
        _ins(q, [(iid, loc, delta, None, None, fact) for iid, delta, fact in rows], day, "count", ref, "очистка остатка", now)
    _tx(work)
    return len(rows)


def history(loc: str, a: str, b: str, limit: int = 1500) -> dict:
    """Движения без продаж. «Отгрузка» знает вторую сторону: куда ушло или откуда пришло."""
    sql, p = "SELECT m.*, i.name, i.unit FROM inv_moves m JOIN inv_items i ON i.id = m.item_id WHERE m.kind <> 'sale' AND m.day >= ? AND m.day <= ?", [a, b]
    if loc:
        sql += " AND m.loc = ?"
        p.append(loc)
    rows = _run(sql + " ORDER BY m.day DESC, m.id DESC LIMIT ?", (*p, limit + 1), fetch="all")
    more, rows = len(rows) > limit, rows[:limit]
    other = {}
    for r in _run("SELECT ref, item_id, loc, kind FROM inv_moves WHERE kind IN ('ship_in', 'ship_out') AND ref LIKE ? AND day >= ? AND day <= ?", ("ship-%", a, b), fetch="all"):
        other[(r["ref"], r["item_id"], r["kind"])] = r["loc"]
    out = []
    for r in rows:
        at = _local(r["created"])
        pair = {"ship_in": "ship_out", "ship_out": "ship_in"}.get(r["kind"])
        out.append({"id": r["id"], "at": at if at[:10] == r["day"] else r["day"], "kind": r["kind"], "loc": r["loc"], "name": r["name"], "unit": r["unit"],
                    "qty": r["qty"], "fact": r["fact"] if r["kind"] in COUNTS else None, "note": r["note"] or "",
                    "other": other.get((r["ref"], r["item_id"], pair)) if pair else None, "lock": str(r["ref"] or "").startswith("nakl")})
    return {"rows": out, "more": more}


def drop(q, rows: list):
    """Удалить движения так, чтобы более поздние инвентаризации остались верными."""
    for r in rows:
        q("DELETE FROM inv_moves WHERE id = ?", (r["id"],))
        absorb(q, r["item_id"], r["loc"], r["day"], -r["qty"], r["id"])


def move_delete(mid: int):
    r = _run("SELECT * FROM inv_moves WHERE id = ?", (mid,), fetch="one")
    if not r or r["kind"] == "sale":
        raise ValueError("Движение не найдено, обновите страницу")
    ref = str(r["ref"] or "")
    if ref.startswith("nakl"):
        raise ValueError("Это строка накладной. Удалите накладную в разделе «Закуп»")

    def work(q):
        if ref.startswith("prod-"):           # выпуск цеха — сырьё и готовый продукт вместе
            rows = q("SELECT * FROM inv_moves WHERE ref = ?", (ref,)).fetchall()
        elif ref.startswith("ship-"):         # отгрузка — обе стороны
            rows = q("SELECT * FROM inv_moves WHERE ref = ? AND item_id = ?", (ref, r["item_id"])).fetchall()
        else:
            rows = [r]
        drop(q, [dict(x) for x in rows])
    _tx(work)


def undo(refs: list) -> int:
    """Отменить записи целиком по их ref."""
    rows = [r for ref in refs for r in _run("SELECT * FROM inv_moves WHERE ref = ?", (ref,), fetch="all")]

    def work(q):
        drop(q, rows)
        for ref in refs:
            q("DELETE FROM ship_ok WHERE acc = ?", (ref,))       # отменённая приёмка снова ждёт подтверждения
    _tx(work)
    return len(rows)


# ---------- ингредиенты ----------
def _name(v) -> str:
    n = " ".join(str(v or "").split())[:80]
    if len(n) < 2:
        raise ValueError("Впишите название ингредиента")
    return n


def item_add(d: dict):
    name, unit = _name(d.get("name")), d.get("unit")
    if unit not in ("g", "ml", "pcs"):
        raise ValueError("Выберите, в чём измеряется")
    low = _base(d.get("min"), d.get("min_unit"), {"name": name, "unit": unit})
    # сравниваем в Python: SQLite не умеет LOWER() для кириллицы
    same = [r for r in _run("SELECT * FROM inv_items", fetch="all") if r["name"].strip().lower() == name.lower()]
    if any(r["active"] for r in same):
        raise ValueError("Такой ингредиент уже есть")
    back = next((r for r in same if r["unit"] == unit), None)      # убирали раньше — вернуть вместе с историей
    pts = memory.points()

    def work(q):
        if back:
            iid = back["id"]
            q("UPDATE inv_items SET active = 1, name = ?, supplier = ? WHERE id = ?", (name, d.get("supplier") or "", iid))
        else:
            iid = dict(q("INSERT INTO inv_items(name, unit, kind, active, supplier, created) VALUES (?, ?, 'raw', 1, ?, ?) RETURNING id",
                         (name, unit, d.get("supplier") or "", _now())).fetchone())["id"]
        if low:
            for p in pts:
                q("DELETE FROM inv_limits WHERE item_id = ? AND loc = ?", (iid, p))
                q("INSERT INTO inv_limits(item_id, loc, min_qty) VALUES (?, ?, ?)", (iid, p, low))
    _tx(work)


def items_save(d: dict) -> int:
    """«Сохранить всё»: только изменённые строки, одной операцией."""
    loc, its = d.get("place"), {i["id"]: i for i in inv.items()}
    if loc not in inv.locations():
        raise ValueError("Выберите место")
    names = {i["id"]: i["name"].strip().lower() for i in its.values()}
    plan, facts, lim = [], {}, limits()
    for r in d.get("rows") or []:
        it = its.get(int(r.get("id") or 0))
        if not it:
            raise ValueError("Ингредиент не найден, обновите страницу")
        up = {}
        if "name" in r:
            up["name"] = _name(r["name"])
            names[it["id"]] = up["name"].lower()
        if "supplier" in r:
            up["supplier"] = str(r["supplier"] or "")[:80]
        if "buy" in r:
            up["buy"] = "sales" if r["buy"] == "sales" else "norm"
        if "wa" in r:
            up["wa"] = 1 if r["wa"] else 0
        if "pack" in r:
            up["pack"] = _base(r["pack"], r.get("pack_unit"), it, zero=True) or None
        old = lim.get((it["id"], loc)) or {}
        new = [_base(r.get(k), r.get(k + "_unit"), it, zero=True) or None if k in r else old.get(c) for k, c in (("min", "min_qty"), ("norm", "norm"))]
        if "start" in r:
            f = _base(r["start"], r.get("start_unit"), it, zero=True)
            if f is not None:
                facts[it["id"]] = f
        plan.append((it["id"], up, new, "min" in r or "norm" in r))
    if len(set(names.values())) != len(names):
        raise ValueError("Два ингредиента получились с одинаковым названием")
    rows = _count_rows(loc, facts, _live_for(loc)) if facts else []
    day, ref, now = _day(None), inv._ref("cnt"), _now()

    def work(q):
        for iid, up, (mn, nm), touched in plan:
            for k, v in up.items():
                q(f"UPDATE inv_items SET {k} = ? WHERE id = ?", (v, iid))
            if touched:
                q("DELETE FROM inv_limits WHERE item_id = ? AND loc = ?", (iid, loc))
                if mn or nm:
                    q("INSERT INTO inv_limits(item_id, loc, min_qty, norm) VALUES (?, ?, ?, ?)", (iid, loc, mn, nm))
        if rows:
            _ins(q, [(iid, loc, delta, None, None, fact) for iid, delta, fact in rows], day, "count", ref, "стартовый остаток", now)
    _tx(work)
    return len(plan)


def item_remove(iid: int):
    used = [d["dish"] for d in inv.dishes() if any(g["item_id"] == iid for g in d["ingredients"])]
    used += ["цех: " + str((_run("SELECT name FROM inv_items WHERE id = ?", (r["item_id"],), fetch="one") or {}).get("name"))
             for r in inv.recipes() if r["item_id"] == iid or any(g["item_id"] == iid for g in r["ingredients"])]
    if used:
        raise ValueError("Сначала уберите ингредиент из техкарт: " + ", ".join(used[:5]) + (f" и ещё {len(used) - 5}" if len(used) > 5 else ""))
    inv.item_delete(iid)


def buy_list(strict: bool = False) -> dict:
    """Что закупить на склад и что довезти точкам. Только продукты с отметкой «в WhatsApp»."""
    y = (local_now().date() - timedelta(days=1)).isoformat()
    cards, al = _cards()
    st, _ = live()
    sold, errs = _sold(y, y) if paloma.connected() else ({}, [])
    if strict and errs:        # неполный заказ поставщику хуже, чем поздний
        raise ValueError("Касса сейчас не отвечает, заказ не посчитать")
    ys = _need(sold, cards, al)
    lim, buy, carry = limits(), [], {p: [] for p in memory.points()}

    def lack(iid, loc):
        n = (lim.get((iid, loc)) or {}).get("norm")
        q = st.get(iid, {}).get(loc)          # учёта ещё не было — сколько не хватает, неизвестно
        return max(0.0, n - max(0.0, q)) if n and q is not None else 0.0
    for i in sorted(inv.items(), key=lambda x: x["name"].lower()):
        if not i["wa"]:
            continue
        x = {"name": i["name"], "unit": i["unit"], "supplier": i["supplier"] or ""}
        q = sum(v.get(i["id"], 0) for v in ys.values()) if i["buy"] == "sales" else lack(i["id"], inv.WAREHOUSE)
        if q > 1e-6:
            buy.append({**x, "qty": q, "by": i["buy"]})
        for p in carry:
            q = lack(i["id"], p)
            if q > 1e-6:
                carry[p].append({**x, "qty": q, "left": st.get(i["id"], {}).get(p, 0)})
    return {"buy": buy, "carry": carry, "yesterday": y}


# ---------- техкарты ----------
def dish_list() -> dict:
    today = local_now().date()
    a, b = (today - timedelta(days=29)).isoformat(), today.isoformat()
    cards, al = _cards()
    g = {}

    def grp(name):
        return g.setdefault(inv.dish_key(name, al), {"names": {}, "cat": "", "menu": {}, "qty": 0.0, "net": 0.0})
    on = paloma.connected()
    errs = []
    if on:
        for point, rows, e in paloma.catalog():
            if e:
                errs.append(e)
            for r in rows:
                x = grp(r["name"])
                x["names"].setdefault(r["name"], 0)
                x["cat"] = x["cat"] or r["category"] or ""
                x["menu"].setdefault(point, {"price": r["price"], "name": r["name"]})
        sold, e = _sold(a, b)
        errs += e
        for ds in sold.values():
            for dish, v in ds.items():
                x = grp(dish)
                x["names"][dish] = x["names"].get(dish, 0) + (v["qty"] or 0)
                x["qty"] += v["qty"] or 0
                x["net"] += v["net"] or 0
    try:
        for m in memory.list_menu():
            if m.get("name"):
                grp(m["name"])["names"].setdefault(m["name"], 0)
    except Exception:
        pass
    out = []
    for k, c in cards.items():
        grp(c["dish"])["names"].setdefault(c["dish"], 0)
    for k, x in g.items():
        c = cards.get(k)
        own = {n: q for n, q in x["names"].items() if inv.norm_dish(n) == k} or x["names"]
        out.append({"key": k, "dish": c["dish"] if c else max(own, key=lambda n: (own[n], n)), "names": sorted(x["names"]), "cat": x["cat"], "menu": x["menu"], "qty": x["qty"],
                    "net": x["net"], "card": {"id": c["id"], "ing": c["ingredients"], "at": _local(c["created"])} if c else None})
    out.sort(key=lambda x: (bool(x["card"]) or not x["qty"], -x["qty"], x["dish"].lower()))
    total, cov = sum(max(0, x["qty"]) for x in out), sum(max(0, x["qty"]) for x in out if x["card"])
    glued = {}
    for al_, d in al.items():
        glued.setdefault(d, []).append(al_)
    show = {n2: n for x in out for n in x["names"] for n2 in [inv.norm_dish(n)]}
    main = {x["key"]: x["dish"] for x in out}
    return {"dishes": out, "connected": on, "errors": errs, "covered": cov / total * 100 if total else None,
            "items": [{"id": i["id"], "name": i["name"], "unit": i["unit"]} for i in sorted(inv.items(), key=lambda x: x["name"].lower())],
            "points": memory.points(), "similar": _similar(out),
            "glued": [{"dish": main.get(d, d), "variants": [{"key": v, "name": show.get(v, v)} for v in sorted(vs)]} for d, vs in sorted(glued.items())]}


def _similar(ds: list) -> list:
    """Похожие названия: буквы почти те же, а числа (0,5 / 1 л, 8 / 16 шт) совпадают."""
    import re
    sig = [(x, x["key"], sorted(re.findall(r"\d+(?:\.\d+)?", x["key"])), " ".join(sorted(x["key"].split()))) for x in ds]
    out = []
    for i, (x, kx, nx, wx) in enumerate(sig):
        for y, ky, ny, wy in sig[i + 1:]:
            if nx == ny and abs(len(kx) - len(ky)) <= 4 and not (x["card"] and y["card"]):
                r = max(SequenceMatcher(None, kx, ky).ratio(), SequenceMatcher(None, wx, wy).ratio())
                if r >= .86:
                    out.append((r, x["dish"], y["dish"]))
    return [{"a": a, "b": b} for _, a, b in sorted(out, reverse=True)[:30]]


def card_save(d: dict):
    """Сохранить состав. Пустой состав — техкарта удаляется."""
    dish = " ".join(str(d.get("dish") or "").split())[:120]
    if not dish:
        raise ValueError("Выберите блюдо")
    al, its, ing = inv.dish_aliases(), {i["id"]: i for i in inv.items()}, []
    for ln in d.get("lines") or []:
        it = its.get(int(ln.get("id") or 0))
        if not it:
            raise ValueError("Ингредиент не найден, обновите страницу")
        x = _base(ln.get("qty"), ln.get("unit"), it)
        if not x:
            raise ValueError(f"{it['name']}: впишите количество")
        if any(g["item_id"] == it["id"] for g in ing):
            raise ValueError(f"{it['name']}: выбран дважды")
        ing.append({"item_id": it["id"], "qty": x})
    key = inv.dish_key(dish, al)
    old = [r["id"] for r in inv.dishes() if inv.dish_key(r["dish"], al) == key]

    def work(q):
        for i in old:
            q("DELETE FROM dish_cards WHERE id = ?", (i,))
        if ing:
            q("INSERT INTO dish_cards(dish, ingredients, created) VALUES (?, ?, ?)", (dish, json.dumps(ing), _now()))
    _tx(work)


def glue(d: dict):
    al = inv.dish_aliases()
    a, b, name = (str(d.get(k) or "").strip() for k in ("a", "b", "main"))
    if not a or not b or name not in (a, b):
        raise ValueError("Выберите два названия и основное из них")
    main, other = inv.dish_key(name, al), inv.dish_key(b if name == a else a, al)
    if main == other:
        raise ValueError("Это уже одно и то же блюдо")
    cards = {}
    for r in inv.dishes():
        cards.setdefault(inv.dish_key(r["dish"], al), []).append(r["id"])
    if main in cards and other in cards:
        raise ValueError("У обоих блюд есть техкарта. Удалите одну из них, потом склейте")

    def work(q):
        q("UPDATE dish_names SET dish = ? WHERE dish = ?", (main, other))
        q("DELETE FROM dish_names WHERE alias IN (?, ?)", (other, main))
        q("INSERT INTO dish_names(alias, dish) VALUES (?, ?)", (other, main))
        for i in cards.get(other, []):
            q("UPDATE dish_cards SET dish = ? WHERE id = ?", (name, i))
    _tx(work)


def unglue(alias: str):
    _run("DELETE FROM dish_names WHERE alias = ?", (inv.norm_dish(alias),))
