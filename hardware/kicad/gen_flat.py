"""Generate the MultiRF Dev Board replication as one KiCad 10 A3 page.

Redrawn from Elektor July/August 2026 pp. 6-11 (Figure 3 schematic + printed
component list), with the ESP32 GPIO net map confirmed against the official
ElektorLabs/MultiRF-Dev-Board repository. See docs/replication-notes.md for the
fidelity rules and CONFIRM items. Blocks connect by global labels; symbols are
embedded so the file opens with no libraries.

    python3 gen_flat.py multirf.kicad_sch
"""

from __future__ import annotations

import json, os, re, sys, uuid
SYM = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols"

def extract(lib, name):
    s = open(f"{SYM}/{lib}.kicad_sym").read()
    key = f'(symbol "{name}"'; i = s.find(key); depth = 0; j = i
    while j < len(s):
        if s[j] == '(': depth += 1
        elif s[j] == ')':
            depth -= 1
            if depth == 0: return s[i:j+1]
        j += 1

def pins(block):
    out = {}
    for m in re.finditer(r'\(pin\s+\w+\s+\w+\s*\(at ([-\d.]+) ([-\d.]+) (\d+)\).*?\(number "([^"]*)"', block, re.S):
        x, y, a, num = m.groups(); out[num] = (float(x), float(y), int(a))
    return out

def load(lib_id, lib, name):
    b = extract(lib, name)
    m = re.search(r'\(extends "([^"]+)"', b)
    if m:
        bb = extract(lib, m.group(1)).replace(m.group(1), name)
        return bb.replace(f'"{name}"', f'"{lib_id}"', 1), pins(bb)
    return b.replace(f'"{name}"', f'"{lib_id}"', 1), pins(b)

def boxsym(libid, name, pinlist, w=10.16):
    """Author a simple rectangular symbol with left/right pins."""
    half = w / 2; rows = (len(pinlist) + 1) // 2
    h = max(rows, 2) * 2.54 + 2.54
    body = f'''(symbol "{libid}"
    (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)
    (property "Reference" "U" (at 0 {h/2+2} 0) (effects (font (size 1.27 1.27))))
    (property "Value" "{name}" (at 0 {-h/2-2} 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (symbol "{name}_0_1"
      (rectangle (start {-half} {round(h/2,3)}) (end {half} {round(-h/2,3)}) (stroke (width 0.254) (type default)) (fill (type background))))
    (symbol "{name}_1_1"\n'''
    left = pinlist[:rows]; right = pinlist[rows:]
    for i, (num, pname) in enumerate(left):
        y = round(h/2 - 2.54 * (i + 1), 3)
        body += f'      (pin passive line (at {-half-3.81} {y} 0) (length 3.81) (name "{pname}" (effects (font (size 1.27 1.27)))) (number "{num}" (effects (font (size 1.27 1.27)))))\n'
    for i, (num, pname) in enumerate(right):
        y = round(h/2 - 2.54 * (i + 1), 3)
        body += f'      (pin passive line (at {half+3.81} {y} 180) (length 3.81) (name "{pname}" (effects (font (size 1.27 1.27)))) (number "{num}" (effects (font (size 1.27 1.27)))))\n'
    body += "    )\n  )"
    return body

# custom module symbols (pin numbers CONFIRM vs Ebyte/Toshiba datasheets)
LDO = boxsym("MultiRF:TCR15AG33", "TCR15AG33",
             [("1","VIN"),("2","GND"),("3","CONTROL"),("4","VBIAS"),("5","SENSE"),("6","VOUT")])
# faithful 30-pin pinout, extracted from the official ElektorLabs schematic
E77 = boxsym("MultiRF:E77-900M22S", "E77-900M22S",
             [("1","PB3"),("2","PB4"),("3","PB5"),("4","PB6"),("5","PB7"),
              ("6","PB8"),("7","PA0"),("8","PA1"),("9","PA2"),("10","PA3"),
              ("11","PA4"),("12","PA5"),("13","GND"),("14","ANT"),("15","GND"),
              ("16","PA8"),("17","NRST"),("18","PA9"),("19","PA11"),("20","PA12"),
              ("21","PA10"),("22","PB12"),("23","PB2"),("24","PB0"),("25","PA15"),
              ("26","PC13"),("27","GND"),("28","VDD"),("29","SWDIO"),("30","SWCLK")], w=16)
# faithful 18-pin pinout, extracted from the official ElektorLabs GPS sheet
GPS = boxsym("MultiRF:EWM108-GN05", "EWM108-GN05",
             [("1","GND"),("2","TXD"),("3","RXD"),("4","1PPS"),("5","NC"),
              ("6","V_BCKP"),("7","NC"),("8","VDD"),("9","PRRSTX"),
              ("10","GND"),("11","RF_IN"),("12","GND"),("13","NC"),
              ("14","ANT_BIAS"),("15","NC"),("16","NC"),("17","NC"),("18","PPTRG")], w=16)

LIBS = {
    "RF_Module:ESP32-S3-WROOM-1": ("RF_Module", "ESP32-S3-WROOM-1"),
    "Connector:USB_C_Receptacle": ("Connector", "USB_C_Receptacle"),
    "Connector:Micro_SD_Card": ("Connector", "Micro_SD_Card"),
    "Connector_Generic:Conn_01x04": ("Connector_Generic", "Conn_01x04"),
    "Connector_Generic:Conn_02x03_Odd_Even": ("Connector_Generic", "Conn_02x03_Odd_Even"),
    "Connector_Generic:Conn_02x04_Odd_Even": ("Connector_Generic", "Conn_02x04_Odd_Even"),
    "Device:R": ("Device", "R"), "Device:C": ("Device", "C"), "Device:L": ("Device", "L"),
    "Device:LED": ("Device", "LED"), "Device:D_Schottky": ("Device", "D_Schottky"),
    "Device:D_TVS": ("Device", "D_TVS"), "Device:Antenna": ("Device", "Antenna"),
    "Switch:SW_Push": ("Switch", "SW_Push"),
    "power:VBUS": ("power", "VBUS"), "power:+5V": ("power", "+5V"),
    "power:+3V3": ("power", "+3V3"), "power:GND": ("power", "GND"),
}
BLK = {"MultiRF:TCR15AG33": LDO, "MultiRF:E77-900M22S": E77, "MultiRF:EWM108-GN05": GPS}
PINS = {k: pins(v) for k, v in BLK.items()}
for lid, (lib, name) in LIBS.items():
    BLK[lid], PINS[lid] = load(lid, lib, name)

def uid(): return str(uuid.uuid4())
ROOT = uid(); PROJECT = "multirf-dev-board"; out = []
def add(s): out.append(s)
def xf(x, y, rot):
    if rot == 90: return -y, x
    if rot == 180: return -x, -y
    if rot == 270: return y, -x
    return x, y

def place(lib_id, ref, value, px, py, rot=0, ref_xy=None, val_xy=None):
    rx, ry = ref_xy or (px + 2.54, py - 3.0); vx, vy = val_xy or (px + 2.54, py + 3.0)
    ap = {}
    for n, (x, y, a) in PINS[lib_id].items():
        X, Y = xf(x, y, rot); ap[n] = (round(px + X, 3), round(py - Y, 3))
    add(f'''  (symbol (lib_id "{lib_id}") (at {px} {py} {rot}) (unit 1)
    (in_bom yes) (on_board yes) (dnp no) (uuid "{uid()}")
    (property "Reference" "{ref}" (at {rx} {ry} 0) (effects (font (size 1.27 1.27)) (justify left)))
    (property "Value" "{value}" (at {vx} {vy} 0) (effects (font (size 1.27 1.27)) (justify left)))
    (property "Footprint" "" (at {px} {py} 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (property "Datasheet" "~" (at {px} {py} 0) (effects (font (size 1.27 1.27)) (hide yes)))''')
    for n in PINS[lib_id]: add(f'    (pin "{n}" (uuid "{uid()}"))')
    add(f'    (instances (project "{PROJECT}" (path "/{ROOT}" (reference "{ref}") (unit 1))))\n  )')
    return ap

_p = [0]
def power(kind, ax, ay):
    _p[0] += 1; ref = f"#PWR{_p[0]:02d}"; voff = ay + 3.81 if kind == "GND" else ay - 3.81
    add(f'''  (symbol (lib_id "power:{kind}") (at {ax} {ay} 0) (unit 1)
    (in_bom yes) (on_board yes) (dnp no) (uuid "{uid()}")
    (property "Reference" "{ref}" (at {ax} {ay} 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (property "Value" "{kind}" (at {ax} {voff} 0) (effects (font (size 1.27 1.27))))
    (pin "1" (uuid "{uid()}"))
    (instances (project "{PROJECT}" (path "/{ROOT}" (reference "{ref}") (unit 1))))
  )''')
def glabel(net, ax, ay, rot=0):
    add(f'  (global_label "{net}" (shape bidirectional) (at {ax} {ay} {rot}) (effects (font (size 1.27 1.27)) (justify left)) (uuid "{uid()}"))')
def wire(p1, p2):
    add(f'  (wire (pts (xy {p1[0]} {p1[1]}) (xy {p2[0]} {p2[1]})) (stroke (width 0) (type default)) (uuid "{uid()}"))')
def note(t, x, y, size=1.27):
    add(f'  (text "{t}" (at {x} {y} 0) (effects (font (size {size} {size})) (justify left)))')

def cap(ref, val, x, y, top, bot="GND"):
    c = place("Device:C", ref, val, x, y)
    (power(top, *c["1"]) if top in ("+3V3","+5V","VBUS") else glabel(top, *c["1"], 90))
    (power(bot, *c["2"]) if bot == "GND" else glabel(bot, *c["2"], 270))
    return c

# ------------------------------------------------------- power entry + LDO
J = place("Connector:USB_C_Receptacle", "K1", "UJ20 USB-C", 40, 210,
          ref_xy=(30, 166), val_xy=(30, 256))
power("VBUS", *J["A4"]); power("GND", *J["A1"]); power("GND", *J["SH"])
for p in ("A6", "B6"): glabel("USB_DP", *J[p])
for p in ("A7", "B7"): glabel("USB_DN", *J[p])
for cc, ref, rx in (("A5", "R1", 72), ("B5", "R2", 82)):
    cx, cy = J[cc]; r = place("Device:R", ref, "4k7", rx, cy + 8)
    wire((cx, cy), (rx, cy)); wire((rx, cy), r["1"]); power("GND", *r["2"])
tv = place("Device:D_TVS", "D1", "SMF05C.TCT", 72, 245, rot=90)
tl, tr = sorted([tv["1"], tv["2"]], key=lambda t: t[0])
glabel("USB_DP", *tl, 180); power("GND", *tr)
note("D1 is the SMF05C 5-line ESD array on VBUS, D+, D- (drawn once, CONFIRM)", 55, 254)
d2 = place("Device:D_Schottky", "D2", "CUHS20S30", 100, 170)
power("VBUS", *d2["2"]); power("+5V", *d2["1"])
IC = place("MultiRF:TCR15AG33", "IC1", "TCR15AG33", 130, 178)
power("+5V", *IC["1"]); power("GND", *IC["2"]); power("+5V", *IC["3"])
power("+3V3", *IC["6"])
gl = place("Device:C", "C4", "1u0", 118, 190); glabel("VBIAS", *IC["4"], 0)
glabel("VBIAS", *gl["1"], 90); power("GND", *gl["2"])
glabel("+3V3S", *IC["5"], 0)   # SENSE tied to output (CONFIRM)
cap("C1", "4u7", 100, 190, "+5V"); cap("C3", "4u7", 148, 190, "+3V3")
cap("C6", "10u", 156, 190, "+3V3")
note("Power: USB-C -> Schottky -> TCR15AG33 1.5A LDO -> 3V3 (article p. 7)", 95, 160)

# ------------------------------------------------------- ESP32-S3 host
e = place("RF_Module:ESP32-S3-WROOM-1", "MOD2", "ESP32-S3-WROOM-1", 130, 80,
          ref_xy=(108, 37), val_xy=(108, 123))
power("+3V3", *e["2"]); power("GND", *e["1"])
for pin, net in {"5": "CE", "6": "CSN1", "7": "GDO0", "12": "SD_CS", "17": "SDA",
                 "18": "SCL", "19": "MOSI", "20": "SCK", "21": "MISO",
                 "22": "LED_GREEN", "8": "BTN1", "9": "BTN2", "4": "IO4",
                 "27": "IO0", "3": "EN", "38": "CSN2"}.items():
    glabel(net, *e[pin], 180)
for pin, net in {"10": "GPS_RXD", "11": "GPS_TXD", "13": "USB_DN", "14": "USB_DP",
                 "23": "LED_RED", "24": "LORA_RX", "25": "LORA_TX",
                 "36": "UART0_N", "37": "UART0_P"}.items():
    glabel(net, *e[pin], 0)
for i, cx in enumerate([172, 178, 184, 190], 8):
    cap(f"C{i}", "100n", cx, 45, "+3V3")
# EN / BOOT
r13 = place("Device:R", "R13", "10k", 86, 30)
power("+3V3", *r13["1"]); glabel("EN", *r13["2"], 270)
sw3 = place("Switch:SW_Push", "SW3", "EN", 86, 45)
a, b = sorted([sw3["1"], sw3["2"]], key=lambda t: t[0])
glabel("EN", *a, 180); power("GND", *b)
sw2 = place("Switch:SW_Push", "SW2", "BOOT", 86, 58)
a, b = sorted([sw2["1"], sw2["2"]], key=lambda t: t[0])
glabel("IO0", *a, 180); power("GND", *b)
sw1 = place("Switch:SW_Push", "SW1", "BTN1", 86, 71)
a, b = sorted([sw1["1"], sw1["2"]], key=lambda t: t[0])
glabel("BTN1", *a, 180); power("GND", *b)
sw4 = place("Switch:SW_Push", "SW4", "BTN2", 86, 84)
a, b = sorted([sw4["1"], sw4["2"]], key=lambda t: t[0])
glabel("BTN2", *a, 180); power("GND", *b)
# status LEDs
for ref, rref, net, col, x in (("LED1", "R6", "LED_RED", "red", 196),
                               ("LED3", "R8", "LED_GREEN", "green", 206)):
    r = place("Device:R", rref, "1k", x, 55)
    glabel(net, *r["1"], 90)
    d = place("Device:LED", ref, col, x, 64, rot=90)
    power("GND", x, 67.81)
# PROG header
k5 = place("Connector_Generic:Conn_02x03_Odd_Even", "K5", "PROG", 62, 105)
for pn, net in (("1", "+3V3p"), ("2", "UART0_P"), ("3", "IO0"),
                ("4", "UART0_N"), ("5", "EN"), ("6", "GNDp")):
    if net == "+3V3p": power("+3V3", *k5[pn])
    elif net == "GNDp": power("GND", *k5[pn])
    else: glabel(net, *k5[pn], 180 if int(pn) % 2 else 0)

# ------------------------------------------------------- radio headers
k2 = place("Connector_Generic:Conn_02x04_Odd_Even", "K2", "E01-2G4M27D nRF24", 245, 40)
for pn, net in (("1", "GNDk"), ("2", "VCCk"), ("3", "CE"), ("4", "CSN2"),
                ("5", "SCK"), ("6", "MOSI"), ("7", "MISO"), ("8", "IRQ")):
    if net == "GNDk": power("GND", *k2[pn])
    elif net == "VCCk": power("+3V3", *k2[pn])
    else: glabel(net, *k2[pn], 180 if int(pn) % 2 else 0)
note("K2 IRQ labeled but unrouted in the original (CONFIRM)", 230, 55)
k3 = place("Connector_Generic:Conn_02x04_Odd_Even", "K3", "E07-M1101D CC1101", 245, 72)
for pn, net in (("1", "GNDc"), ("2", "VCCc"), ("3", "GDO0"), ("4", "CSN1"),
                ("5", "SCK"), ("6", "MOSI"), ("7", "MISO"), ("8", "GDO2")):
    if net == "GNDc": power("GND", *k3[pn])
    elif net == "VCCc": power("+3V3", *k3[pn])
    else: glabel(net, *k3[pn], 180 if int(pn) % 2 else 0)
note("K3 GDO2 on header only (CONFIRM)", 230, 87)

# ------------------------------------------------------- LoRa module
m1 = place("MultiRF:E77-900M22S", "MOD1", "E77-900M22S", 250, 120)
for g in ("13", "15", "27"): power("GND", *m1[g])
power("+3V3", *m1["28"])
glabel("LORA_TX", *m1["9"], 180)    # module PA2 TX net (official map)
glabel("LORA_RX", *m1["10"], 180)   # module PA3 RX net
glabel("LORA_BOOT", *m1["7"], 180)  # PA0
glabel("SWDIO", *m1["29"], 0); glabel("SWCLK", *m1["30"], 0); glabel("NRST", *m1["17"], 0)
ant1 = place("Device:Antenna", "ANT1", "868MHz", 280, 104)
glabel("LORA_ANT", *m1["14"], 0); glabel("LORA_ANT", *ant1["1"], 270)
for pn, rref, lref, x in (("1", "R7", "LED2", 226), ("2", "R9", "LED4", 234), ("3", "R12", "LED5", 242)):
    glabel(f"PB{2+int(pn)}", *m1[pn], 180)
    r = place("Device:R", rref, "1k", x, 145)
    glabel(f"PB{int(pn)-3}", *r["1"], 90)
    place("Device:LED", lref, "red", x, 154, rot=90)
    power("GND", x, 157.81)
cap("C2", "100n", 280, 130, "+3V3"); cap("C5", "100n", 288, 130, "+3V3")
note("LoRa TX/RX/JOIN status LEDs on PB3-PB5 (article p. 7)", 220, 162)

# ------------------------------------------------------- GPS
m3 = place("MultiRF:EWM108-GN05", "MOD3", "EWM108-GN05", 250, 195)
for g in ("1", "10", "12"): power("GND", *m3[g])
power("+3V3", *m3["8"])
glabel("GPS_TXD", *m3["2"], 180)
glabel("GPS_RXD", *m3["3"], 180)
glabel("1PPS", *m3["4"], 180)
glabel("VBCKP", *m3["6"], 180)
glabel("PRRSTX", *m3["9"], 180)
d3 = place("Device:D_Schottky", "D3", "PMEG2010ER", 218, 178)
power("+3V3", *d3["2"]); glabel("VBCKP", *d3["1"], 0)
c12 = place("Device:C", "C12", "0.22F", 224, 186)
glabel("VBCKP", *c12["1"], 90); power("GND", *c12["2"])
glabel("RFIN", *m3["11"], 0); glabel("ANTB", *m3["14"], 0)
l1 = place("Device:L", "L1", "82n", 284, 192, rot=90)
la, lb = sorted([l1["1"], l1["2"]], key=lambda t: t[0])
glabel("ANTB", *la, 180); glabel("GPSANT", *lb, 0)
c14 = place("Device:C", "C14", "56p", 278, 202)
glabel("RFIN", *c14["1"], 90); glabel("GPSANT", *c14["2"], 270)
ant2 = place("Device:Antenna", "AE1", "GPS 1575", 298, 185)
glabel("GPSANT", *ant2["1"], 270)
cap("C15", "4u7", 292, 210, "+3V3"); cap("C13", "10u", 300, 210, "+3V3")
note("GPS backup: D3 + C12 supercap into V_BCKP; antenna bias tee L1 + C14 (Fig. 3)", 214, 222)

# ------------------------------------------------------- microSD
sd = place("Connector:Micro_SD_Card", "K4", "MEM2085", 150, 250,
           ref_xy=(136, 236), val_xy=(136, 264))
sdp = {"2": "SD_CS", "3": "SD_MO", "5": "SD_SCK", "7": "SD_MI"}
for pn, net in sdp.items(): glabel(net, *sd[pn], 180)
power("+3V3", *sd["4"]); power("GND", *sd["6"])
try: power("GND", *sd["SH"])
except KeyError: pass
for ref, a, bnet, x in (("R3", "SCK", "SD_SCK", 96), ("R4", "MOSI", "SD_MO", 104), ("R5", "MISO", "SD_MI", 112)):
    r = place("Device:R", ref, "100R", x, 245, rot=90)
    ra, rb = sorted([r["1"], r["2"]], key=lambda t: t[0])
    glabel(a, *ra, 180); glabel(bnet, *rb, 0)
cap("C7", "10n", 190, 245, "+3V3")
note("SD shares the SPI bus through 100R series resistors R3-R5", 90, 258)

# ------------------------------------------------------- I2C + expansion
r10 = place("Device:R", "R10", "10k", 205, 100); power("+3V3", *r10["1"]); glabel("SDA", *r10["2"], 270)
r11 = place("Device:R", "R11", "10k", 213, 100); power("+3V3", *r11["1"]); glabel("SCL", *r11["2"], 270)
for ref, val, x, nets in (("J1", "OLED", 320, ("GND", "+3V3", "SCL", "SDA")),
                          ("J2", "OLED", 330, ("GND", "+3V3", "SCL", "SDA")),
                          ("K6", "Grove I2C", 340, ("SCL", "SDA", "+3V3", "GND")),
                          ("K7", "Qwiic", 350, ("GND", "+3V3", "SDA", "SCL")),
                          ("K8", "Grove GPS", 360, ("GPS_RXD", "GPS_TXD", "+3V3", "GND"))):
    j = place("Connector_Generic:Conn_01x04", ref, val, x, 60, ref_xy=(x - 4, 50), val_xy=(x - 4, 72))
    for i, net in enumerate(nets, 1):
        ax, ay = j[str(i)]
        if net == "GND": power("GND", ax, ay)
        elif net == "+3V3": power("+3V3", ax, ay)
        else: glabel(net, ax, ay, 0)
note("I2C expansion: OLED J1/J2, Grove K6, Qwiic K7; K8 exposes the GPS UART (p. 9)", 312, 80)

note("MultiRF Dev Board . Elektor 7-8/2026 pp. 6-11 . replication, see docs/replication-notes.md", 30, 20, 2.0)

libsym = "\n".join(BLK[k] for k in list(BLK))
doc = f'''(kicad_sch
  (version 20250114) (generator "gen_flat") (generator_version "10.0")
  (uuid "{ROOT}") (paper "A3")
  (title_block (title "MultiRF Dev Board (Elektor 7-8/2026), KiCad replication") (rev "0.1"))
  (lib_symbols
{libsym}
  )
{chr(10).join(out)}
  (sheet_instances (path "/" (page "1")))
  (embedded_fonts no)
)
'''
outpath = sys.argv[1] if len(sys.argv) > 1 else "multirf.kicad_sch"
open(outpath, "w").write(doc)
pro = outpath[:-len(".kicad_sch")] + ".kicad_pro"
open(pro, "w").write(json.dumps({
    "meta": {"filename": os.path.basename(pro), "version": 1},
    "schematic": {}, "sheets": [[ROOT, "Root"]],
    "libraries": {"pinned_footprint_libs": [], "pinned_symbol_libs": []},
}, indent=2))
print("wrote", outpath, "and", pro)
