"""Загрузка склада и техкарт из Excel одним файлом (листы «Склад», «Техкарты», «Названия»)."""
import io
import json
from datetime import date, datetime, timedelta

import inventory
import memory
from invoices import _tx
from memory import _now, _run, local_now

UNITS = {"кг": "kg", "г": "g", "л": "l", "мл": "ml", "шт": "pcs"}


def _s(v):
    return " ".join(str(v if v is not None else "").split())


def _n(v, where, low=None):
    if v is None or _s(v) in ("", "-", "—"):
        return None
    try:
        x = float(str(v).replace(" ", "").replace("\u00a0", "").replace(",", "."))
    except ValueError:
        raise ValueError(f"{where}: «{_s(v)}» не число")
    if not abs(x) < 1e9 or (low is not None and x < low):
        raise ValueError(f"{where}: проверьте число {_s(v)}")
    return x


def parse(data: bytes) -> dict:
    import openpyxl
    try:
        wb = openpyxl.load_workbook(io.BytesIO(data), data_only=True, read_only=False)
        ws, wd = wb["Склад"], wb["Техкарты"]
    except Exception:
        raise ValueError("Нужен файл Excel (.xlsx) с листами «Склад» и «Техкарты»")
    day = ws["B1"].value
    if isinstance(day, datetime):
        day = day.date()
    if not isinstance(day, date):
        try:
            day = datetime.strptime(_s(day), "%d.%m.%Y").date()
        except ValueError:
            raise ValueError("Лист «Склад», ячейка B1: впишите дату остатков, например 26.12.2026")
    if day > local_now().date():
        raise ValueError("Дата остатков ещё не наступила")

    head = [_s(c.value) for c in ws[3]]
    cols = {}
    for loc in inventory.locations():
        hit = [i for i, h in enumerate(head) if h.lower() == loc.lower()] or \
              [i for i, h in enumerate(head) if h and h.lower().split()[0] == loc.lower().split()[0]]
        if not hit:
            raise ValueError(f"Лист «Склад»: нет столбца «{loc}»")
        cols[loc] = hit[0]
    extra = {k: head.index(k) for k in ("Норма склада", "Поставщик") if k in head}
    items = {}
    for r, row in enumerate(ws.iter_rows(min_row=4, values_only=True), 4):
        name = _s(row[0])[:80]
        if not name:
            continue
        unit = UNITS.get(_s(row[1]).lower())
        if not unit:
            raise ValueError(f"Лист «Склад», строка {r}: единица должна быть кг, г, л, мл или шт")
        if name.lower() in items:
            raise ValueError(f"Лист «Склад», строка {r}: «{name}» повторяется")
        m = inventory.MULT[unit]
        st = {loc: _n(row[c], f"Лист «Склад», строка {r}") for loc, c in cols.items()}
        norm = _n(row[extra["Норма склада"]], f"Лист «Склад», строка {r}", 0) if "Норма склада" in extra else None
        items[name.lower()] = {"name": name, "unit": inventory.BASE[unit], "stock": {k: v * m for k, v in st.items() if v is not None},
                               "norm": norm * m if norm else None, "supplier": _s(row[extra["Поставщик"]]) if "Поставщик" in extra else ""}
    dishes = {}
    for r, row in enumerate(wd.iter_rows(min_row=2, max_col=4, values_only=True), 2):
        dish, prod, qty, unit = _s(row[0]), _s(row[1]), row[2], UNITS.get(_s(row[3]).lower())
        if not dish and not prod:
            continue
        w = f"Лист «Техкарты», строка {r}"
        it = items.get(prod.lower())
        if not dish or not it:
            raise ValueError(f"{w}: продукта «{prod}» нет на листе «Склад»" if dish else f"{w}: нет названия блюда")
        q = _n(qty, w, 0)
        if not q or not unit or inventory.BASE[unit] != it["unit"]:
            raise ValueError(f"{w}: проверьте количество и единицу")
        d = dishes.setdefault(inventory.norm_dish(dish), {"dish": dish, "ing": {}})
        if prod.lower() in d["ing"]:
            raise ValueError(f"{w}: «{prod}» в блюде повторяется")
        d["ing"][prod.lower()] = q * inventory.MULT[unit]
    names = {}
    if "Названия" in wb.sheetnames:
        for row in wb["Названия"].iter_rows(min_row=2, max_col=2, values_only=True):
            a, b = _s(row[0]), _s(row[1])
            if a and b and inventory.norm_dish(a) in dishes and inventory.norm_dish(b) not in dishes:
                names[inventory.norm_dish(b)] = inventory.norm_dish(a)
    if not items:
        raise ValueError("Лист «Склад» пустой")
    return {"day": day.isoformat(), "items": items, "dishes": dishes, "names": names}


def plan(p: dict) -> dict:
    """Что изменится — показать до загрузки. Здесь же проверка, что единицы не расходятся с уже заведёнными."""
    have = {i["name"].strip().lower(): i for i in inventory.items()}
    bad = [x["name"] for k, x in p["items"].items() if k in have and have[k]["unit"] != x["unit"]]
    if bad:
        raise ValueError("На сайте у этих продуктов другая единица измерения, исправьте в файле или удалите их на сайте: " + ", ".join(bad))
    cards = {inventory.norm_dish(d["dish"]) for d in inventory.dishes()}
    return {"day": p["day"], "items_new": sum(k not in have for k in p["items"]), "items_old": sum(k in have for k in p["items"]),
            "dishes_new": sum(k not in cards for k in p["dishes"]), "dishes_old": sum(k in cards for k in p["dishes"]),
            "negative": sum(v < 0 for x in p["items"].values() for v in x["stock"].values())}


def apply(p: dict) -> dict:
    res = plan(p)
    have = {i["name"].strip().lower(): i["id"] for i in inventory.items()}
    old_cards = {}
    for d in inventory.dishes():
        old_cards.setdefault(inventory.norm_dish(d["dish"]), []).append(d["id"])
    day, now, ref = p["day"], _now(), inventory._ref("imp")
    cur = {(r["item_id"], r["loc"]): r["q"] or 0 for r in _run("SELECT item_id, loc, SUM(qty) AS q FROM inv_moves WHERE day <= ? GROUP BY item_id, loc", (day,), fetch="all")}
    import stockroom
    lim = stockroom.limits()
    d0, points = date.fromisoformat(day), memory.points()
    today = d0 == local_now().date()           # остатки на сегодня: продажи после загрузки спишутся сами
    sold = stockroom._sold(day, day)[0] if today else {}
    cards, al = stockroom._cards()

    def work(q):
        ids = {}
        for k, x in p["items"].items():
            if k in have:
                ids[k] = have[k]
            else:
                ids[k] = dict(q("INSERT INTO inv_items(name, unit, kind, active, created) VALUES (?, ?, 'raw', 1, ?) RETURNING id", (x["name"], x["unit"], now)).fetchone())["id"]
        names = {**al, **p["names"]}
        fresh = {names.get(k, k): {"ingredients": [{"item_id": ids[i], "qty": v} for i, v in d["ing"].items()]} for k, d in p["dishes"].items()}
        spent = stockroom._need(sold, {**cards, **fresh}, names)      # уже продано сегодня: в остатках файла это учтено
        for k, x in p["items"].items():
            q("UPDATE inv_items SET supplier = ? WHERE id = ?", (x["supplier"], ids[k]))
            mn = lim.get((ids[k], inventory.WAREHOUSE), {}).get("min_qty")
            q("DELETE FROM inv_limits WHERE item_id = ? AND loc = ?", (ids[k], inventory.WAREHOUSE))
            if mn or x["norm"]:
                q("INSERT INTO inv_limits(item_id, loc, min_qty, norm) VALUES (?, ?, ?, ?)", (ids[k], inventory.WAREHOUSE, mn, x["norm"]))
            for loc, target in x["stock"].items():
                delta = target - cur.get((ids[k], loc), 0) + spent.get(loc, {}).get(ids[k], 0)
                if abs(delta) > 1e-6 or (ids[k], loc) not in cur:      # движения после даты файла не трогаем
                    q("INSERT INTO inv_moves(day, item_id, loc, qty, kind, ref, note, fact, created) VALUES (?, ?, ?, ?, 'import', ?, 'остатки из файла', ?, ?)",
                      (day, ids[k], loc, delta, ref, target, now))
        for k, d in p["dishes"].items():
            for did in old_cards.get(k, []):
                q("DELETE FROM dish_cards WHERE id = ?", (did,))
            q("INSERT INTO dish_cards(dish, ingredients, created) VALUES (?, ?, ?)",
              (d["dish"], json.dumps([{"item_id": ids[i], "qty": v} for i, v in d["ing"].items()]), now))
        for a, b in p["names"].items():
            q("DELETE FROM dish_names WHERE alias = ?", (a,))
            q("INSERT INTO dish_names(alias, dish) VALUES (?, ?)", (a, b))
        # продажи до даты файла в остатках уже учтены — второй раз не списывать
        for point in points:
            for i in range(40):
                key = f"invsale:{point}:{(d0 - timedelta(days=i)).isoformat()}"
                q("DELETE FROM settings WHERE k = ?", (key,))
                if i or point not in sold:
                    q("INSERT INTO settings(k, v) VALUES (?, ?)", (key, now))
        q("DELETE FROM settings WHERE k = 'inv_import_day'")
        q("INSERT INTO settings(k, v) VALUES ('inv_import_day', ?)", (day,))
    with inventory._sync_lock:
        _tx(work)
    return res
