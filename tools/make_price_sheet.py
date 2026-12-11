"""Creates Resincraftcode-PRICES.xlsx from the app's real item list (run once, or again when new items are added).
Anna fills the yellow cells. tools/sheet_to_prices.py turns the filled sheet into prices.js for the app."""
import json, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
D = json.load(open(sys.argv[1])); OUT = sys.argv[2]
P = D["prices"]
Y = PatternFill("solid", fgColor="FFF3B0"); H = PatternFill("solid", fgColor="0E3F57"); G = PatternFill("solid", fgColor="EEF3F4")
thin = Side(style="thin", color="C8D3D6"); B = Border(left=thin, right=thin, top=thin, bottom=thin)
wb = Workbook()

def sheet(name, headers, rows, widths, note=None):
    ws = wb.create_sheet(name)
    r0 = 1
    if note:
        ws.cell(1, 1, note).font = Font(italic=True, color="5C7480"); ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(headers)); ws.row_dimensions[1].height = 34
        ws.cell(1, 1).alignment = Alignment(wrap_text=True, vertical="top"); r0 = 2
    for c, h in enumerate(headers, 1):
        x = ws.cell(r0, c, h); x.font = Font(bold=True, color="FFFFFF"); x.fill = H; x.alignment = Alignment(horizontal="center"); x.border = B
    for i, row in enumerate(rows, r0 + 1):
        for c, v in enumerate(row, 1):
            x = ws.cell(i, c, v); x.border = B
            if c == len(headers): x.fill = Y; x.number_format = '#,##0" ฿"'; x.alignment = Alignment(horizontal="right")
            elif c > 1 and headers[c - 1] in ("ID", "Section", "Size"): x.fill = G; x.font = Font(color="7A8A90")
    for c, w in enumerate(widths, 1): ws.column_dimensions[chr(64 + c)].width = w
    ws.freeze_panes = ws.cell(r0 + 1, 1)
    return ws

# ---- Start here
ws = wb.active; ws.title = "START HERE"
lines = [
 ("How this price sheet works", True),
 ("1. Fill ONLY the yellow cells (prices in Thai baht). Leave a cell empty = 0 baht (free / included).", False),
 ("2. Total price of an order = Base price of the item + Style + Glitter + Charms/flowers + Edge + Chain + Tassel + Extras + Size.", False),
 ("3. Example: Letter keychain 150 + Swirled ink 20 + Gold glitter 10 + Frog charm 20 + Tassel 10 = 210 ฿", False),
 ("4. When you are finished, send me the file (or tell me the Google Sheet link). I read it and put every price into the app.", False),
 ("5. Show prices on the website: change the cell below to YES when you want customers to see prices (NO keeps them hidden).", False),
 ("", False),
 ("Show prices in the app?", True),
 ("YES", False),
 ("", False),
 ("Sheets:  Base items · Styles · Glitter · Charms and flowers · Chain · Tassel · Edge · Extras · Sizes (boards and canvases)", False),
]
for i, (t, b) in enumerate(lines, 1):
    c = ws.cell(i, 1, t); c.font = Font(bold=b, size=14 if i == 1 else 11, color="0E3F57" if b else "000000"); c.alignment = Alignment(wrap_text=True, vertical="top")
ws["A9"].fill = Y; ws["A9"].font = Font(bold=True, size=12); ws["A9"].border = B
dv = DataValidation(type="list", formula1='"YES,NO"', allow_blank=False); ws.add_data_validation(dv); dv.add("A9")
ws.column_dimensions["A"].width = 110

# ---- Base items
def section(s):
    i = s["id"]
    if len(i) == 1: return "Keychains · letters"
    if i.startswith("game") or i == "domino-set": return "Games"
    if s.get("wood") or i.startswith("board"): return "Wooden boards"
    if i.startswith("canvas"): return "Canvases"
    if i in ("pen", "bookmark", "feather", "comb", "comb-moon", "hairpin", "blade") or i.startswith("bm-"): return "Accessories"
    if i in ("bowl", "bowl-big", "tray-round", "coaster", "soap", "wood-coaster", "coaster-set"): return "Dining and kitchen"
    return "Keychains · shapes"
KEY100 = ["heartset", "circle", "curved", "g-dolphin", "halfheart-l", "halfheart-r", "heart", "g-jelly", "g-tail", "oval", "g-paw", "square", "g-shell", "star", "g-starfish", "tag", "pick", "wing"]
SHAPE_PRICE = {k: 100 for k in KEY100}
SHAPE_PRICE.update({"pen": 200, "blade": 200, "hairpin": 250, "comb": 250, "comb-moon": 250, "feather": 150, "bookmark": 150, "bm-bunny": 150, "bm-cat": 150, "bm-hearts": 150, "bm-paw": 150, "bm-paws": 150, "bm-pebbles": 150, "bm-glass1": 150, "bm-glass2": 150,
  "game-ttt": 750, "domino-set": 750, "game-chess": "ASK", "coaster": 150, "coaster-stone": 150, "coaster-set": 750, "soap": 350, "bowl": "ASK", "bowl-big": "ASK", "tray-round": 750})
REMOVED = {"tray-oval", "tray-tall", "light-holder"}
rows = [(s.get("name", s["id"]), s["id"], section(s), s.get("size") or "", SHAPE_PRICE.get(s["id"], "")) for s in D["shapes"] if s["id"] not in REMOVED]
rows.append(("Letter keychain (any letter A–Z)", "LETTER", "Keychains · letters", "", 100))
rows.sort(key=lambda r: (r[2], r[0]))
sheet("Base items", ["Item", "ID", "Section", "Size", "Base price"], rows, [34, 20, 24, 10, 16], "Base price of each item BEFORE glitter, charms and other extras. (Boards and canvases: see the Sizes sheet too.)")
# ---- Styles
sheet("Styles", ["Style", "ID", "Extra price"], [("Clear (no colour)", "clear", 0), ("Smooth blend (gradient)", "gradient", 50), ("Swirled ink", "ink", 50), ("Sea style (ocean)", "ocean", 50)], [30, 14, 16], "Added to the base price.")
# ---- Glitter
gl = [("ANY GLITTER (flat price, counted once)", "ANY", 30)] + [(g["name"], g["id"], "") for g in D["glitters"]]
gl += [("Gradient glitter: fine", "g-fine", ""), ("Gradient glitter: chunky", "g-chunky", ""), ("Gradient glitter: holographic", "g-holo", "")]
gl.append(("Gold leaf flakes (foil)", "goldleaf", ""))
sheet("Glitter", ["Glitter", "ID", "Price"], gl, [32, 14, 14], "Price when this glitter is used in a piece. Counted ONCE per colour, however much is used.")
# ---- Charms and flowers
groups = {"": "Other", "small": "Mini figures", "charms": "Charms", "flowers": "Pressed flowers", "paperflowers": "Paper flowers", "dried": "Dried flowers", "nature": "Nature", "trees": "Trees", "sea": "Sea shells and animals", "lights": "Lights"}
ad = sorted(D["addins"], key=lambda a: (groups.get(a["group"], a["group"]), a["name"]))
sheet("Charms and flowers", ["Item", "ID", "Section", "Price each"], [(a["name"], a["id"], groups.get(a["group"], a["group"]), 30) for a in ad], [38, 20, 24, 14], "Price for ONE of this item inside a piece.")
# ---- chain, tassel, edge, extras
sheet("Chain", ["Hardware", "ID", "Price"], [(k, k, 50) for k in P["hardware"]], [30, 14, 14], "Key ring and chain options. (ring = plain ring, ringchain = ring with chain, ...)")
sheet("Tassel", ["Tassel", "ID", "Price"], [(k, k, 0 if k == "none" else 30) for k in P["tassel"]] + [("Ombre tassel (extra)", "ombre", "")], [30, 14, 14])
sheet("Edge", ["Edge", "ID", "Price"], [(k, k, "") for k in P["edge"]], [30, 14, 14], "Coloured or metal edge around the piece.")
ex = [(k, k, "") for k in P["extra"]] + [("Customer paints on it", "paint", ""), ("Matching second keychain", "secondKeychain", ""), ("Different back side", "back-different", "")]
sheet("Extras", ["Extra", "ID", "Price"], ex, [34, 18, 14])
# ---- sizes (fixed choices)
SZ = [(30, 40), (50, 60), (60, 90), (80, 100)]
RD = [15, 30]
CP = {(30, 40): 700, (50, 60): 2000, (60, 90): 8000, (80, 100): 11000}
RP = {15: 1200, 30: 3800}
rows = [(f"Canvas {w} × {h} cm", f"canvas-rect|{w}x{h}", CP.get((w, h), "")) for w, h in SZ] + [(f"Canvas ROUND ⌀ {w} cm", f"canvas-rect|{w}x{w}r", RP[w]) for w in RD] + [(f"Wooden cutting board {w} × {h} cm (fixed price, any design)", f"board-rect|{w}x{h}", {(30, 40): 500, (50, 60): 750}.get((w, h), "")) for w, h in [(30, 40), (50, 60), (80, 100)]]
sheet("Sizes", ["Item", "ID", "Price"], rows, [36, 24, 14], "Canvases and wooden boards come in these fixed sizes only. The price here is ADDED to the base price. (Put the full price in this column and leave Base price empty, or the other way round.)")

# ---- shop items (the finished pieces for sale in the shop)
import os
SHOP = json.load(open(os.environ["SHOP_JSON"])) if os.environ.get("SHOP_JSON") else []
PRE = {"g-fruit-bowl": (1000, ""), "g-tail": (1500, ""), "g-canvas": (11000, "80 × 100 cm"), "g-round": (700, ""), "g-coaster-sea": (150, "1 cup stand"), "g-paddle": (300, ""), "g-bookmark": (150, ""), "g-platter": (1500, ""), "g-sea-shells": (700, "30 × 40 cm"),
 "g-purple-pen": (250, ""), "g-pen-blue": (250, ""), "g-pen-ink": (250, ""), "g-pen": (250, ""),
 "g-gold-chess": ("ASK", "Made to order"), "g-domino": (750, ""), "g-wood-ocean-stand": (450, ""), "g-chess-sand": (350, ""),
 "g-coaster-ink": (150, "per cup stand"), "g-coaster-stone": (150, "per cup stand"), "g-paint1": (350, ""), "g-ruffle-bowl": (450, ""), "g-lychee-bowl": (450, ""), "g-nuts-dish": (450, ""), "g-tealight": (100, ""),
 "g-pinkboard": (2000, ""), "g-tree": (2700, ""),
 "g-sea-wide": (10000, "100 × 80 cm"), "g-beach-lounger": (250, "15 × 15 cm"), "g-paint3": (700, "30 × 40 cm"), "g-paint4": (700, "30 × 40 cm"), "g-plum": (3800, "⌀ 30 cm"), "g-feather-canvas": (500, "100 × 40 cm"), "g-night-round": (1200, "⌀ 15 cm"), "g-night-coaster": (100, ""), "g-birthday-canvas": ("ASK", "Made to order")}
KEYCH = {"pink-heartbeat", "golden-hour", "andaman-bloom", "froggy-pond", "phuket-shoreline", "g-key-w", "g-round-pendant", "g-key-es", "g-key-e", "g-key-a-star", "g-key-k", "g-key-tail"}
rows = []
for it in SHOP:
    k = it["key"]; pr, sz = PRE.get(k, (150, "") if k in KEYCH else ("", ""))
    SOLD = {"g-gold-chess", "g-sea-wide", "g-canvas"}
    rows.append((it["name"], k, it["sec"] if it["sec"] != "preset" else "Ready-made keychain", sz, pr, "Sold out" if k in SOLD else "Available"))
ws = sheet("Shop items", ["Item", "ID", "Section", "Size (shown in the shop)", "Price", "Status"], rows, [44, 24, 26, 24, 14, 14], "The finished pieces for sale in the shop. Price and size are shown on the shop card. Leave the price empty to show no price. Type ASK to show Discuss with Anna instead of a price.")
dvs = DataValidation(type="list", formula1='"Available,Sold out"', allow_blank=False); ws.add_data_validation(dvs)
for r in range(3, ws.max_row + 1):
    ws.cell(r, 4).fill = Y; ws.cell(r, 5).fill = Y; ws.cell(r, 6).fill = Y; ws.cell(r, 5).number_format = '#,##0" ฿"'; dvs.add(ws.cell(r, 6))
wb.save(OUT)
print("saved", OUT)
