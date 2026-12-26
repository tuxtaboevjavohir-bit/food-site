"""Накладные по фото: проверенная накладная одной операцией попадает в «Закуп» (сумма) и на склад (товары)."""
import json
from datetime import datetime

import inventory
import memory
from memory import _now, _run, local_now


class Duplicate(ValueError):
    """Такая накладная уже сохранена."""


def init():
    pk = "SERIAL PRIMARY KEY" if memory.USE_PG else "INTEGER PRIMARY KEY AUTOINCREMENT"
    _run(f"CREATE TABLE IF NOT EXISTS invoices (id {pk}, day TEXT NOT NULL, supplier_id INTEGER NOT NULL, total REAL NOT NULL, "
         "split TEXT NOT NULL, loc TEXT, lines TEXT NOT NULL, ref TEXT NOT NULL, created TEXT)")


def _num(v, what):
    try:
        n = float(v)
    except (TypeError, ValueError):
        raise ValueError(f"Проверьте: {what}")
    if not 0 < n < 1e10:                       # заодно отсекает NaN и бесконечность
        raise ValueError(f"Проверьте: {what}")
    return n


def _tx(fn):
    """Всё или ничего: если на середине ошибка, в базе не останется половины накладной."""
    with memory._lock:
        conn = memory._connect()
        try:
            cur = conn.cursor()

            def q(sql, params=()):
                cur.execute(sql.replace("?", "%s") if memory.USE_PG else sql, params)
                return cur
            out = fn(q)
            conn.commit()
            return out
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()


def save(d: dict) -> int:
    day = str(d.get("day") or "")[:10]
    try:
        datetime.strptime(day, "%Y-%m-%d")
    except ValueError:
        raise ValueError("Проверьте дату накладной")
    if day > local_now().date().isoformat():
        raise ValueError("Дата накладной ещё не наступила")
    sid = int(d.get("supplier_id") or 0)
    if sid not in {s["id"] for s in memory.supplier_list(active_only=True)}:
        raise ValueError("Выберите поставщика")
    total = round(_num(d.get("total"), "итоговая сумма"), 2)
    pts = memory.points()
    split = {p: round(_num(v, f"сумма точки {p}"), 2) for p, v in (d.get("split") or {}).items() if v}
    if not split or any(p not in pts for p in split):
        raise ValueError("Выберите точку")
    if abs(sum(split.values()) - total) > 1:
        raise ValueError("Суммы по точкам не сходятся с итогом накладной")
    loc = d.get("loc") or ""
    if loc and loc not in inventory.locations():
        raise ValueError("Выберите, куда принять товар")

    imp = memory.get_setting("inv_import_day", "") if loc else ""
    if imp and day < imp:                      # этот товар уже внутри загруженных остатков
        raise ValueError(f"Остатки склада загружены на {imp[8:10]}.{imp[5:7]}, эта накладная в них уже учтена. Выберите «Не принимать, только закуп»")
    known = {i["id"]: i for i in inventory.items()}
    by_name = {i["name"].strip().lower(): i for i in known.values()}
    lines, new = [], {}
    for n, ln in enumerate(d.get("lines") or [], 1):
        name = str(ln.get("name") or "").strip()[:80]
        if len(name) < 2:
            raise ValueError(f"Строка {n}: впишите название")
        unit = ln.get("unit")
        if unit not in inventory.MULT:
            raise ValueError(f"Строка {n}: выберите единицу")
        qty, price = _num(ln.get("qty"), f"строка {n}, количество"), _num(ln.get("price"), f"строка {n}, цена")
        base = inventory.BASE[unit]
        iid = int(ln.get("item_id") or 0)
        if iid and iid not in known:
            raise ValueError(f"Строка {n}: продукт не найден, выберите другой")
        it = known.get(iid) or by_name.get(name.lower())
        have = it["unit"] if it else new.setdefault(name.lower(), (name, base))[1]
        if loc and have != base:               # иначе 2 коробки записались бы как 2 грамма
            raise ValueError(f"Строка {n} «{name}»: на складе учёт в «{ {'g': 'кг', 'ml': 'л', 'pcs': 'шт'}[have] }», поставьте ту же единицу")
        # цена на складе хранится за кг / л / шт
        big = price * (1000 if unit in ("g", "ml") else 1)
        lines.append({"name": name, "item_id": it["id"] if it else 0, "qty": qty, "unit": unit, "price": price,
                      "base": qty * inventory.MULT[unit], "big": big})
    if not lines:
        raise ValueError("В накладной нет строк")
    if not d.get("force"):
        for r in _run("SELECT total FROM invoices WHERE day = ? AND supplier_id = ?", (day, sid), fetch="all"):
            if abs(r["total"] - total) < 1:
                raise Duplicate("Накладная с этой датой, поставщиком и суммой уже сохранена")

    import stockroom
    ref, now = inventory._ref("nakl"), _now()
    sup = next(s["name"] for s in memory.supplier_list() if s["id"] == sid)

    def work(q):
        if loc:
            made = {}
            kind = "in" if loc == inventory.WAREHOUSE else "ship_in"   # сразу на точку = отгрузка точке (для контроля)
            for ln in lines:
                key = ln["name"].lower()
                if not ln["item_id"]:
                    if key not in made:
                        made[key] = dict(q("INSERT INTO inv_items(name, unit, kind, price, active, created) VALUES (?, ?, 'raw', ?, 1, ?) RETURNING id",
                                           (ln["name"], inventory.BASE[ln["unit"]], ln["big"], now)).fetchone())["id"]
                    ln["item_id"] = made[key]
                q("UPDATE inv_items SET price = ? WHERE id = ?", (ln["big"], ln["item_id"]))
                stockroom.absorb(q, ln["item_id"], loc, day, ln["base"])
                q("INSERT INTO inv_moves(day, item_id, loc, qty, kind, ref, note, price, created) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                  (day, ln["item_id"], loc, ln["base"], kind, ref, f"Накладная: {sup}", ln["big"], now))
        for p, v in split.items():             # src = 'day' — сумма видна в таблице дня и прибавляется к уже введённой
            q("INSERT INTO purchases(supplier_id, kind, amount, day, point, note, created, src) VALUES (?, 'buy', ?, ?, ?, 'накладная', ?, 'day')",
              (sid, v, day, p, now))
        keep = [{k: ln[k] for k in ("name", "item_id", "qty", "unit", "price")} for ln in lines]
        return dict(q("INSERT INTO invoices(day, supplier_id, total, split, loc, lines, ref, created) VALUES (?, ?, ?, ?, ?, ?, ?, ?) RETURNING id",
                      (day, sid, total, json.dumps(split, ensure_ascii=False), loc, json.dumps(keep, ensure_ascii=False), ref, now)).fetchone())["id"]
    return _tx(work)


def recent(limit: int = 30) -> list:
    out = []
    for r in _run("SELECT i.*, s.name AS supplier FROM invoices i LEFT JOIN suppliers s ON s.id = i.supplier_id ORDER BY i.day DESC, i.id DESC LIMIT ?",
                  (limit,), fetch="all"):
        out.append({"id": r["id"], "day": r["day"], "supplier": r["supplier"] or "?", "total": r["total"], "loc": r["loc"] or "",
                    "split": json.loads(r["split"]), "lines": json.loads(r["lines"])})
    return out


def delete(iid: int):
    """Отменить накладную: товары уходят со склада, сумма вычитается из закупа дня."""
    r = _run("SELECT * FROM invoices WHERE id = ?", (iid,), fetch="one")
    if not r:
        raise ValueError("Накладная не найдена")
    import stockroom

    def work(q):
        stockroom.drop(q, [dict(x) for x in q("SELECT * FROM inv_moves WHERE ref = ?", (r["ref"],)).fetchall()])
        for p, v in json.loads(r["split"]).items():
            rows = [dict(x) for x in q("SELECT id, amount FROM purchases WHERE day = ? AND supplier_id = ? AND point = ? AND kind = 'buy' AND src = 'day' "
                                       "ORDER BY id DESC", (r["day"], r["supplier_id"], p)).fetchall()]
            rows.sort(key=lambda x: abs(x["amount"] - v) > 0.01)      # сначала точное совпадение
            for x in rows:
                if v <= 0.004:
                    break
                cut = min(v, x["amount"])
                v -= cut
                if x["amount"] - cut < 0.01:
                    q("DELETE FROM purchases WHERE id = ?", (x["id"],))
                else:
                    q("UPDATE purchases SET amount = ? WHERE id = ?", (round(x["amount"] - cut, 2), x["id"]))
        q("DELETE FROM invoices WHERE id = ?", (iid,))
    _tx(work)
