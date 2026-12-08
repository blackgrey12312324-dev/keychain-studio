"""Reads the filled Resincraftcode-PRICES.xlsx and writes prices.js (the app loads it after config.js).
Usage: python3 tools/sheet_to_prices.py Resincraftcode-PRICES.xlsx prices.js"""
import sys, json
from openpyxl import load_workbook
wb = load_workbook(sys.argv[1], data_only=True)
def num(v):
    if v in (None, ""): return 0
    try: return float(str(v).replace("฿", "").replace(",", "").strip())
    except ValueError: return 0
def table(name, blank_none=False):
    ws = wb[name]; out = {}
    for r in range(2, ws.max_row + 1):
        i = ws.cell(r, 2).value
        if i in (None, "ID"): continue
        v = ws.cell(r, ws.max_column).value
        if blank_none and v in (None, ""): continue      # empty = use the app default
        out[str(i)] = num(v)
    return out
show = str(wb["START HERE"]["A9"].value or "NO").strip().upper() == "YES"
shape = table("Base items", True)
shape_ask = []
_ws = wb["Base items"]
for _r in range(2, _ws.max_row + 1):
    if str(_ws.cell(_r, _ws.max_column).value or "").strip().lower() in ("ask", "discuss", "contact"):
        shape_ask.append(str(_ws.cell(_r, 2).value)); shape.pop(str(_ws.cell(_r, 2).value), None); style = table("Styles"); gl = table("Glitter"); ad = table("Charms and flowers")
hw = table("Chain"); tas = table("Tassel"); edge = table("Edge"); ex = table("Extras"); size = table("Sizes")
shop = {}
ws = wb["Shop items"]
for r in range(3, ws.max_row + 1):
    k = ws.cell(r, 2).value
    if not k: continue
    raw = ws.cell(r, 5).value; ask = str(raw or "").strip().lower() in ("ask", "discuss", "contact")
    sold = str(ws.cell(r, 6).value or "").strip().lower() in ("sold out", "sold", "unavailable")
    pr = 0 if ask else num(raw); sz = str(ws.cell(r, 4).value or "").strip()
    if pr or sz or ask or sold: shop[str(k)] = {"price": pr, "size": sz, "ask": ask, "sold": sold}
shop = {}
ws = wb["Shop items"]
for r in range(3, ws.max_row + 1):
    k = ws.cell(r, 2).value
    if not k: continue
    raw = ws.cell(r, 5).value; ask = str(raw or "").strip().lower() in ("ask", "discuss", "contact")
    sold = str(ws.cell(r, 6).value or "").strip().lower() in ("sold out", "sold", "unavailable")
    pr = 0 if ask else num(raw); sz = str(ws.cell(r, 4).value or "").strip()
    if pr or sz or ask or sold: shop[str(k)] = {"price": pr, "size": sz, "ask": ask, "sold": sold}
P = {
  "show": show, "shape": shape, "style": style, "glitter": gl, "addin": ad,
  "hardware": hw, "tassel": {k: v for k, v in tas.items() if k != "ombre"}, "ombre": tas.get("ombre", 0),
  "edge": edge, "paint": ex.get("paint", 0), "secondKeychain": ex.get("secondKeychain", 0), "backDifferent": ex.get("back-different", 0),
  "extra": {k: v for k, v in ex.items() if k not in ("paint", "secondKeychain", "back-different")}, "size": size, "shop": shop, "shapeAsk": shape_ask, "glitterAny": gl.pop("ANY", 0),
}
js = "/* GENERATED from Resincraftcode-PRICES.xlsx by tools/sheet_to_prices.py - do not edit by hand */\nCONFIG.priceSheet = " + json.dumps(P, indent=1, ensure_ascii=False) + ";\n"
js += "if (CONFIG.priceSheet) { CONFIG.showPrices = CONFIG.priceSheet.show; }\n"
open(sys.argv[2], "w").write(js)
print("wrote", sys.argv[2], "| items with a price:", sum(1 for k in (shape, style, gl, ad, hw, tas, edge, ex, size) for v in k.values() if v))
