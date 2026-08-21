"""Shared KiCad 10 generator helpers (symbol embed, place, power, labels, wires).

Imported by gen_flat.py; the LIBS dict and blocks live there. Proven pipeline
from the uhf-rfid-reader and inventor-lab boards.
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

LIBS = {
    "Connector_Generic:Conn_01x02": ("Connector_Generic", "Conn_01x02"),
    "Connector_Generic:Conn_01x03": ("Connector_Generic", "Conn_01x03"),
    "Connector_Generic:Conn_01x04": ("Connector_Generic", "Conn_01x04"),
    "Connector_Generic:Conn_01x05": ("Connector_Generic", "Conn_01x05"),
    "Connector_Generic:Conn_01x06": ("Connector_Generic", "Conn_01x06"),
    "Connector_Generic:Conn_01x12": ("Connector_Generic", "Conn_01x12"),
    "Connector_Generic:Conn_01x20": ("Connector_Generic", "Conn_01x20"),
    "Device:R": ("Device", "R"), "Device:LED": ("Device", "LED"),
    "Transistor_BJT:2N3904": ("Transistor_BJT", "2N3904"),
    "Diode:1N4148": ("Diode", "1N4148"),
    "Relay:SANYOU_SRD_Form_C": ("Relay", "SANYOU_SRD_Form_C"),
    "Transistor_Array:ULN2003": ("Transistor_Array", "ULN2003"),
    "power:+5V": ("power", "+5V"), "power:+3V3": ("power", "+3V3"),
    "power:GND": ("power", "GND"),
}
BLK, PINS = {}, {}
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
    rx, ry = ref_xy or (px + 2.54, py - 3.0)
    vx, vy = val_xy or (px + 2.54, py + 3.0)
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

