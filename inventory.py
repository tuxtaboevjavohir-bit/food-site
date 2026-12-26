"""Учёт продуктов: склад сырья → цех (полуфабрикаты) → отгрузка на точки → продажи (техкарты) → пересчёт.

Всё хранится движениями (inv_moves): остаток = сумма движений по продукту и месту.
Количество — в базовых единицах: граммы (g), миллилитры (ml), штуки (pcs).
"""
import json
import re
from datetime import datetime

import memory
from memory import _now, _run, local_now

WAREHOUSE = "Склад / цех"
BASE = {"g": "g", "kg": "g", "ml": "ml", "l": "ml", "pcs": "pcs"}
MULT = {"g": 1, "kg": 1000, "ml": 1, "l": 1000, "pcs": 1}
BIG = {"g": "kg", "ml": "l", "pcs": "pcs"}            # в чём показываем цену и остаток


def init():
    pk = "SERIAL PRIMARY KEY" if memory.USE_PG else "INTEGER PRIMARY KEY AUTOINCREMENT"
    _run(f"CREATE TABLE IF NOT EXISTS inv_items (id {pk}, name TEXT NOT NULL, unit TEXT NOT NULL, kind TEXT NOT NULL DEFAULT 'raw', "
         "price REAL, active INTEGER NOT NULL DEFAULT 1, created TEXT)")
    _run(f"CREATE TABLE IF NOT EXISTS inv_moves (id {pk}, day TEXT NOT NULL, item_id INTEGER NOT NULL, loc TEXT NOT NULL, qty REAL NOT NULL, "
         "kind TEXT NOT NULL, ref TEXT, note TEXT, price REAL, created TEXT)")
    _run(f"CREATE TABLE IF NOT EXISTS inv_recipes (id {pk}, item_id INTEGER NOT NULL, out_qty REAL NOT NULL, ingredients TEXT NOT NULL, created TEXT)")
    _run(f"CREATE TABLE IF NOT EXISTS dish_cards (id {pk}, dish TEXT NOT NULL, ingredients TEXT NOT NULL, created TEXT)")
    _run("CREATE TABLE IF NOT EXISTS item_costs (name TEXT PRIMARY KEY, cost REAL NOT NULL, updated TEXT)")
    try:  # состав себестоимости: [{name, amount}] — хлеб 100 ₸, соус 20 ₸…
        _run("ALTER TABLE item_costs ADD COLUMN IF NOT EXISTS parts TEXT" if memory.USE_PG else "ALTER TABLE item_costs ADD COLUMN parts TEXT")
    except Exception:
        pass
    _run("CREATE TABLE IF NOT EXISTS dish_names (alias TEXT PRIMARY KEY, dish TEXT NOT NULL)")
    for col in ("norm REAL", "supplier TEXT"):   # норма запаса на складе (в базовых единицах) и у кого закупаем
        try:
            _run(f"ALTER TABLE inv_items ADD COLUMN {'IF NOT EXISTS ' if memory.USE_PG else ''}{col}")
        except Exception:
            pass
    # один раз: перенести старый «Склад» (остатки по строкам) в новый учёт
    if not _run("SELECT v FROM settings WHERE k = 'inv_migrated_v1'", fetch="one"):
        try:
            for r in _run("SELECT * FROM stock", fetch="all"):
                if not (r["qty"] or 0):
                    continue
                unit = r["unit"] if r["unit"] in BASE else "pcs"
                iid = _item_by_name(r["name"], BASE[unit], create=True)
                loc = r["point"] or WAREHOUSE
                _run("INSERT INTO inv_moves(day, item_id, loc, qty, kind, ref, note, created) VALUES (?, ?, ?, ?, 'count', 'migr', 'перенос из старого склада', ?)",
                     (local_now().date().isoformat(), iid, loc, float(r["qty"]) * MULT[unit], _now()))
        except Exception:
            pass
        _run("INSERT INTO settings(k, v) VALUES ('inv_migrated_v1', ?)", (_now(),))


def norm_dish(name) -> str:
    """«Крылья 8шт» = «Крылья 8 шт», «Coca-Cola 1L» = «Coca-Cola 1л», «Sprite 0,5» = «Sprite 0.5»."""
    s = " ".join(str(name or "").lower().replace("ё", "е").split())
    s = re.sub(r"(?<=\d),(?=\d)", ".", s)
    s = re.sub(r"(\d)\s*(?:l|л)\b", r"\1л", s)
    s = re.sub(r"(\d)\s*шт\b", r"\1 шт", s)
    return re.sub(r"(\d\.\d+)л\b", r"\1", s)


def dish_aliases() -> dict:
    """{написание на кассе: основное название} — одно блюдо на разных кассах записано по-разному."""
    return {r["alias"]: r["dish"] for r in _run("SELECT alias, dish FROM dish_names", fetch="all")}


def dish_key(name, aliases: dict) -> str:
    k = norm_dish(name)
    return aliases.get(k, k)


def locations() -> list:
    return [WAREHOUSE] + memory.points()


def _to_base(qty, unit):
    unit = unit if unit in MULT else "pcs"
    return float(qty or 0) * MULT[unit]


def _item_by_name(name, unit="g", create=False):
    r = _run("SELECT id FROM inv_items WHERE LOWER(name) = LOWER(?)", (name.strip(),), fetch="one")
    if r:
        return r["id"]
    if not create:
        return None
    _run("INSERT INTO inv_items(name, unit, kind, active, created) VALUES (?, ?, 'raw', 1, ?)", (name.strip()[:80], BASE.get(unit, "pcs"), _now()))
    return _run("SELECT MAX(id) AS m FROM inv_items", fetch="one")["m"]


# ---------- продукты ----------
def items() -> list:
    return _run("SELECT * FROM inv_items WHERE active = 1 ORDER BY kind, name", fetch="all")


def item_delete(iid: int):
    _run("UPDATE inv_items SET active = 0 WHERE id = ?", (iid,))


def _item(iid):
    r = _run("SELECT * FROM inv_items WHERE id = ?", (iid,), fetch="one")
    if not r:
        raise ValueError("Продукт не найден")
    return r


# ---------- остатки ----------
def stock() -> dict:
    """{item_id: {место: количество в базовых единицах}}"""
    out = {}
    for r in _run("SELECT item_id, loc, SUM(qty) AS q FROM inv_moves GROUP BY item_id, loc", fetch="all"):
        out.setdefault(r["item_id"], {})[r["loc"]] = r["q"] or 0
    return out


def _move(day, iid, loc, qty, kind, ref="", note="", price=None):
    _run("INSERT INTO inv_moves(day, item_id, loc, qty, kind, ref, note, price, created) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
         (day, iid, loc, qty, kind, ref, note[:200], price, _now()))


def _day(d):
    day = (d or local_now().date().isoformat())[:10]
    datetime.strptime(day, "%Y-%m-%d")
    return day


def _ref(prefix):
    return f"{prefix}-{datetime.now().strftime('%Y%m%d%H%M%S%f')}"


def _lines(lines):
    out = []
    for ln in lines or []:
        q = _to_base(ln.get("qty"), ln.get("unit"))
        if q > 0 and ln.get("item_id"):
            out.append((int(ln["item_id"]), q, ln))
    if not out:
        raise ValueError("Добавьте хотя бы одну строку с количеством")
    return out


# ---------- цех: рецепты полуфабрикатов ----------
def recipes() -> list:
    out = []
    for r in _run("SELECT * FROM inv_recipes ORDER BY id", fetch="all"):
        out.append(dict(r, ingredients=json.loads(r["ingredients"] or "[]")))
    return out


def recipe_save(d: dict, rid: int = 0):
    iid = int(d.get("item_id") or 0)
    _item(iid)
    out_qty = _to_base(d.get("out_qty"), d.get("out_unit"))
    if out_qty <= 0:
        raise ValueError("Сколько получается продукта?")
    ing = [{"item_id": i, "qty": q} for i, q, _ in _lines(d.get("ingredients"))]
    _run("UPDATE inv_items SET kind = 'semi' WHERE id = ?", (iid,))
    if rid:
        _run("UPDATE inv_recipes SET item_id = ?, out_qty = ?, ingredients = ? WHERE id = ?", (iid, out_qty, json.dumps(ing), rid))
    else:
        _run("DELETE FROM inv_recipes WHERE item_id = ?", (iid,))
        _run("INSERT INTO inv_recipes(item_id, out_qty, ingredients, created) VALUES (?, ?, ?, ?)", (iid, out_qty, json.dumps(ing), _now()))


def recipe_delete(rid: int):
    _run("DELETE FROM inv_recipes WHERE id = ?", (rid,))


def produce(d: dict):
    """Цех сделал продукт: сырьё по рецепту списывается со склада, готовый продукт прибавляется."""
    r = _run("SELECT * FROM inv_recipes WHERE id = ?", (int(d.get("recipe_id") or 0),), fetch="one")
    if not r:
        raise ValueError("Рецепт не найден")
    qty = _to_base(d.get("qty"), d.get("unit"))
    if qty <= 0:
        raise ValueError("Сколько сделали?")
    k = qty / r["out_qty"]
    day, ref = _day(d.get("day")), _ref("prod")
    who = (d.get("who") or "").strip()
    for ing in json.loads(r["ingredients"]):
        _move(day, ing["item_id"], WAREHOUSE, -ing["qty"] * k, "prod_out", ref, who)
    _move(day, r["item_id"], WAREHOUSE, qty, "prod_in", ref, who)
    return ref


# ---------- себестоимость ----------
def unit_costs() -> dict:
    """Цена за базовую единицу (₸ за 1 г / 1 мл / 1 шт). Для полуфабриката — по рецепту, если нет своей цены."""
    its = {r["id"]: r for r in _run("SELECT * FROM inv_items", fetch="all")}
    rec = {r["item_id"]: r for r in recipes()}
    memo = {}

    def cost(iid, depth=0):
        if iid in memo:
            return memo[iid]
        it = its.get(iid)
        c = None
        if it and it["price"]:
            c = it["price"] / MULT[BIG[it["unit"]]]
        elif iid in rec and depth < 5:
            total = 0.0
            for ing in rec[iid]["ingredients"]:
                ci = cost(ing["item_id"], depth + 1)
                if ci is None:
                    total = None
                    break
                total += ci * ing["qty"]
            c = total / rec[iid]["out_qty"] if total is not None and rec[iid]["out_qty"] else None
        memo[iid] = c
        return c
    return {iid: cost(iid) for iid in its}


# ---------- техкарты блюд ----------
def dishes() -> list:
    return [dict(r, ingredients=json.loads(r["ingredients"] or "[]")) for r in _run("SELECT * FROM dish_cards ORDER BY dish", fetch="all")]


def state() -> dict:
    return {"items": items(), "locations": locations(), "warehouse": WAREHOUSE, "stock": stock(), "recipes": recipes(),
            "costs": unit_costs(), "points": memory.points()}


# ---------- контроль: по продажам должно уйти vs отгружено ----------
def control(frm: str, to: str, sold: dict, st: dict | None = None) -> dict:
    """sold = {точка: {блюдо: {qty, net, est}}} из Paloma.
    Для каждой точки и продукта: отгружено за период, должно было уйти по техкартам, разница, пересчёт."""
    al = dish_aliases()
    cards = {dish_key(d["dish"], al): d for d in dishes()}
    costs = unit_costs()
    its = {r["id"]: r for r in _run("SELECT * FROM inv_items", fetch="all")}
    shipped, counted = {}, {}
    for r in _run("SELECT loc, item_id, kind, SUM(qty) AS q FROM inv_moves WHERE day >= ? AND day <= ? AND kind IN ('ship_in', 'count', 'writeoff') GROUP BY loc, item_id, kind",
                  (frm, to), fetch="all"):
        tgt = shipped if r["kind"] == "ship_in" else counted
        tgt.setdefault(r["loc"], {})[r["item_id"]] = tgt.get(r["loc"], {}).get(r["item_id"], 0) + (r["q"] or 0)
    st = stock() if st is None else st
    out = {}
    for point in memory.points():
        need, no_card, dish_rows = {}, [], []
        for dish, v in (sold.get(point) or {}).items():
            c = cards.get(dish_key(dish, al))
            if not c:
                if v["qty"] or v["net"]:
                    no_card.append({"dish": dish, "qty": v["qty"], "net": v["net"]})
                continue
            cost = 0.0
            for ing in c["ingredients"]:
                need[ing["item_id"]] = need.get(ing["item_id"], 0) + ing["qty"] * (v["qty"] or 0)
                cost += (costs.get(ing["item_id"]) or 0) * ing["qty"]
            price = v["net"] / v["qty"] if v["qty"] else 0
            dish_rows.append({"dish": dish, "qty": v["qty"], "net": v["net"], "est": v.get("est"), "cost": cost,
                              "food_cost": cost / price * 100 if price else None})
        rows = []
        for iid in sorted(set(need) | set(shipped.get(point, {})) | set(counted.get(point, {})), key=lambda i: (its.get(i) or {}).get("name", "")):
            it = its.get(iid) or {"name": "?", "unit": "pcs"}
            sh, nd = shipped.get(point, {}).get(iid, 0), need.get(iid, 0)
            cnt = counted.get(point, {}).get(iid, 0)
            rows.append({"item_id": iid, "name": it["name"], "unit": it["unit"], "shipped": sh, "need": nd, "diff": sh - nd,
                         "counted": cnt, "counted_money": cnt * (costs.get(iid) or 0), "stock": st.get(iid, {}).get(point, 0),
                         "diff_money": (sh - nd) * (costs.get(iid) or 0)})
        sold_net = sum(v["net"] for v in (sold.get(point) or {}).values())
        card_net = sum(r["net"] for r in dish_rows)                 # фудкост — только по блюдам с техкартой
        food = sum(r["cost"] * (r["qty"] or 0) for r in dish_rows)
        out[point] = {"rows": rows, "no_card": sorted(no_card, key=lambda x: -x["net"]), "dishes": sorted(dish_rows, key=lambda x: -x["net"]),
                      "sold_net": sold_net, "card_net": card_net, "food_cost_sum": food, "food_cost_pct": food / card_net * 100 if card_net else None}
    return {"from": frm, "to": to, "points": out}


# ---------- продажи списывают продукты с остатка точки (раз в день, за закрытые дни) ----------
_sync_lock = __import__("threading").Lock()       # короткий: запись дня продаж
_sync_run = __import__("threading").Lock()        # одно списание за раз


def sync_sales(sold_fn, max_days: int = 21) -> int:
    """Для каждой точки и каждого закрытого дня (до вчера) — один раз списать продукты по техкартам проданных блюд.
    sold_fn(from, to) -> {точка: {блюдо: {qty, ...}}}. Возвращает число обработанных дней."""
    from datetime import timedelta

    from invoices import _tx
    if not _sync_run.acquire(blocking=False):
        return 0
    try:
        al = dish_aliases()
        cards = {dish_key(d["dish"], al): d for d in dishes()}
        if not cards:
            return 0
        now = local_now()
        today = now.date()
        # первые 20 минут после полуночи касса может отдать вчерашние продажи из кэша без последних чеков
        end = today if now.hour or now.minute >= 20 else today - timedelta(days=1)
        done = 0
        for point in memory.points():
            first = _run("SELECT MIN(day) AS d FROM inv_moves WHERE loc = ? AND kind IN ('ship_in', 'count', 'import')", (point,), fetch="one")["d"]
            if not first:
                continue
            d = max(datetime.strptime(first, "%Y-%m-%d").date(), today - timedelta(days=max_days))
            while d < end:
                day, d = d.isoformat(), d + timedelta(days=1)
                key = f"invsale:{point}:{day}"
                if _run("SELECT v FROM settings WHERE k = ?", (key,), fetch="one"):
                    continue
                sold = (sold_fn(day, day) or {}).get(point)
                if sold is None:        # касса не ответила — день не закрываем, попробуем в следующий раз
                    continue
                need = {}
                for dish, v in sold.items():
                    c = cards.get(dish_key(dish, al))
                    for ing in (c["ingredients"] if c else []):
                        need[ing["item_id"]] = need.get(ing["item_id"], 0) + ing["qty"] * (v.get("qty") or 0)

                def work(q):
                    if q("SELECT v FROM settings WHERE k = ?", (key,)).fetchone():
                        return 0
                    for iid, x in need.items():
                        if x:
                            q("INSERT INTO inv_moves(day, item_id, loc, qty, kind, ref, note, created) VALUES (?, ?, ?, ?, 'sale', ?, 'продажи по техкартам', ?)",
                              (day, iid, point, -x, f"sale-{day}", _now()))
                    q("INSERT INTO settings(k, v) VALUES (?, ?)", (key, _now()))
                    return 1
                with _sync_lock:
                    done += _tx(work)
        return done
    finally:
        _sync_run.release()


# ---------- себестоимость позиций и доход ----------
def cost_set(name: str, cost, parts=None) -> None:
    """Себестоимость одной позиции кассы (₸ за 1 шт). Если есть состав — сумма состава. Пусто или 0 — убрать."""
    name = (name or "").strip()
    if not name:
        return
    parts = [{"name": str(x.get("name", "")).strip()[:60], "amount": round(float(x.get("amount") or 0), 2)}
             for x in (parts or []) if str(x.get("name", "")).strip() and float(x.get("amount") or 0) > 0]
    if parts:
        cost = sum(x["amount"] for x in parts)
    _run("DELETE FROM item_costs WHERE LOWER(name) = LOWER(?)", (name,))
    if cost and float(cost) > 0:
        _run("INSERT INTO item_costs(name, cost, updated, parts) VALUES (?, ?, ?, ?)", (name, float(cost), _now(), json.dumps(parts, ensure_ascii=False) if parts else None))


def cost_parts() -> dict:
    """{позиция в нижнем регистре: [{name, amount}]} и последняя цена каждого продукта (для подсказки)."""
    out, last = {}, {}
    for r in _run("SELECT name, parts, updated FROM item_costs WHERE parts IS NOT NULL ORDER BY updated", fetch="all"):
        try:
            ps = json.loads(r["parts"] or "[]")
        except Exception:
            ps = []
        out[r["name"].strip().lower()] = ps
        for x in ps:
            last[x["name"]] = x["amount"]
    return {"parts": out, "last": last}


def costs_map() -> dict:
    """{название в нижнем регистре: (себестоимость, источник)}. Своя цифра важнее техкарты."""
    out, al = {}, dish_aliases()
    uc = unit_costs()
    for d in dishes():
        total, ok = 0.0, bool(d["ingredients"])
        for ing in d["ingredients"]:
            c = uc.get(ing["item_id"])
            if c is None:
                ok = False
                break
            total += c * ing["qty"]
        if ok and total > 0:
            out[dish_key(d["dish"], al)] = (total, "card")
    for r in _run("SELECT name, cost FROM item_costs", fetch="all"):
        out[r["name"].strip().lower()] = out[dish_key(r["name"], al)] = (r["cost"], "manual")
    return out


def profit(rev: dict, sold_days: dict, point: str = "") -> dict:
    """rev = {точка: {день: выручка}}, sold_days = {день: {точка: {позиция: {qty, net}}}}.
    Доход = выручка − себестоимость проданного (кол-во × себестоимость позиции)."""
    cm, al = costs_map(), dish_aliases()
    pts = [p for p in memory.points() if not point or p == point]
    days, items, by_point = [], {}, {p: {"rev": 0.0, "cogs": 0.0, "net": 0.0, "covered": 0.0} for p in pts}
    for day in sorted(set(sold_days) | {d for p in pts for d in (rev.get(p) or {})}):
        row = {"day": day, "rev": 0.0, "cogs": 0.0, "net": 0.0, "covered": 0.0}
        for p in pts:
            r = (rev.get(p) or {}).get(day, 0) or 0
            cogs = net = cov = 0.0
            for name, v in ((sold_days.get(day) or {}).get(p) or {}).items():
                q, n = v.get("qty") or 0, v.get("net") or 0
                c = cm.get(name.strip().lower()) or cm.get(dish_key(name, al))
                key = " ".join(name.lower().split())  # «Донер Куриный» и «Донер куриный» — одна позиция
                it = items.setdefault(key, {"name": name, "qty": 0.0, "net": 0.0, "cost": c[0] if c else None, "source": c[1] if c else None, "_v": {}})
                it["_v"][name] = it["_v"].get(name, 0) + q
                it["qty"] += q
                it["net"] += n
                net += n
                if c:
                    cogs += c[0] * q
                    cov += n
            for k, v in (("rev", r), ("cogs", cogs), ("net", net), ("covered", cov)):
                by_point[p][k] += v
                row[k] += v
        row["profit"] = row["rev"] - row["cogs"]
        days.append(row)
    for b in by_point.values():
        b["profit"] = b["rev"] - b["cogs"]
    tot = {k: sum(b[k] for b in by_point.values()) for k in ("rev", "cogs", "net", "covered", "profit")}
    cp = cost_parts()
    lst = []
    for it in items.values():
        v = it.pop("_v", {})
        if v:
            it["name"] = max(v, key=v.get)  # показываем написание, которое продаётся чаще
            if len(v) > 1:
                it["variants"] = sorted(v)
        it["parts"] = cp["parts"].get(it["name"].strip().lower(), [])
        it["cogs"] = (it["cost"] or 0) * it["qty"]
        it["price"] = it["net"] / it["qty"] if it["qty"] else 0
        it["pct"] = it["cost"] / it["price"] * 100 if it["cost"] and it["price"] else None
        lst.append(it)
    lst.sort(key=lambda x: -x["net"])
    return {"days": days, "by_point": by_point, "total": tot, "items": lst, "last_prices": cp["last"],
            "missing": sum(1 for x in lst if x["cost"] is None and x["net"] > 0)}
