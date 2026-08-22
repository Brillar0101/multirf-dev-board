"""Build the MultiRF Dev Board placement board and 3D-render it.

93.83 x 59.24 mm, matching the article (p. 9), with the printed placement
strategy: ESP32-S3 central with the OLED headers above it, nRF24 (2.4 GHz)
above the LoRa (868 MHz) on the right, CC1101 (433 MHz) and GPS (1.575 GHz)
on the left, microSD on top, antennas at opposite edges. The Ebyte stamp
modules (E77, EWM108) are represented by 2x05 socket rows with silk labels,
an honest placement approximation noted in the README. Not yet routed.

Run with KiCad's pcbnew python, then:
    kicad-cli pcb render --rotate "-25,0,-30" --perspective --quality high \
        --floor --background opaque --output board.png multirf.kicad_pcb
"""
import pcbnew, math
FP = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"
b = pcbnew.CreateEmptyBoard()

def add(ref, lib, name, x, y, rot=0, hideref=False):
    fp = pcbnew.FootprintLoad(f"{FP}/{lib}.pretty", name)
    if fp is None: print("MISS", lib, name); return None
    fp.SetReference(ref); fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y)))
    fp.SetOrientationDegrees(rot)
    if hideref: fp.Reference().SetVisible(False)
    b.Add(fp); return fp

C6 = ("Capacitor_SMD", "C_0603_1608Metric"); R6P = ("Resistor_SMD", "R_0603_1608Metric")
SOCK = ("Connector_PinSocket_2.54mm", "PinSocket_{n}_P2.54mm_Vertical")

# center: ESP32 with OLED headers above
add("MOD2", "RF_Module", "ESP32-S3-WROOM-1", 42, 26)
add("J1", SOCK[0], SOCK[1].format(n="1x04"), 30, 8, 90)
add("J2", SOCK[0], SOCK[1].format(n="1x04"), 50, 8, 90)
# top-left: microSD + SPI series resistors
add("K4", "Connector_Card", "microSD_HC_Hirose_DM3AT-SF-PEJM5", 12, 8)
add("R3", *R6P, 24, 14, 90, hideref=True); add("R4", *R6P, 26.5, 14, 90, hideref=True)
add("R5", *R6P, 29, 14, 90, hideref=True)
# left: PROG, CC1101 header, GPS module + antenna
add("K5", SOCK[0], SOCK[1].format(n="2x03"), 8, 22)
add("K3", SOCK[0], SOCK[1].format(n="2x04"), 8, 34)
add("MOD3", SOCK[0], SOCK[1].format(n="2x05"), 16, 47)
add("AE1", "Connector_Coaxial", "U.FL_Hirose_U.FL-R-SMT-1_Vertical", 5, 52, 90)
add("D3", "Diode_SMD", "D_SOD-123", 24, 44, hideref=True)
add("C12", "Capacitor_SMD", "C_1210_3225Metric", 28, 47)
add("L1", *C6, 24, 52, hideref=True); add("C14", *C6, 24, 55, hideref=True)
# right: nRF24 above LoRa, SMA at the edge
add("K2", SOCK[0], SOCK[1].format(n="2x04"), 78, 10)
add("MOD1", SOCK[0], SOCK[1].format(n="2x05"), 76, 28)
add("ANT1", "Connector_Coaxial", "SMA_Amphenol_132134_Vertical", 89, 28, 90)
for ref, x in (("LED2", 66), ("LED4", 70), ("LED5", 74)):
    add(ref, "LED_SMD", "LED_0805_2012Metric", x, 40, hideref=True)
for ref, x in (("R7", 66), ("R9", 70), ("R12", 74)):
    add(ref, *R6P, x, 43, hideref=True)
# buttons column right of ESP32
for ref, y in (("SW3", 12), ("SW2", 20), ("SW1", 28), ("SW4", 36)):
    add(ref, "Button_Switch_SMD", "SW_Push_SPST_NO_Alps_SKRK", 58, y)
add("LED1", "LED_SMD", "LED_0805_2012Metric", 63, 44, hideref=True)
add("LED3", "LED_SMD", "LED_0805_2012Metric", 63, 47, hideref=True)
add("R6", *R6P, 66, 46, hideref=True); add("R8", *R6P, 66, 49, hideref=True)
# bottom: USB-C at left edge, power chain along the bottom
add("K1", "Connector_USB", "USB_C_Receptacle_GCT_USB4085", 1.5, 42, 270)
add("D1", "Package_TO_SOT_SMD", "SOT-23-6", 14, 52, hideref=True)
add("D2", "Diode_SMD", "D_SOD-123", 18.5, 55, hideref=True)
add("IC1", "Package_TO_SOT_SMD", "SOT-23-6", 32, 52)
for ref, x in (("C1", 36.5), ("C4", 39), ("C3", 41.5), ("C6", 44)):
    add(ref, *C6, x, 53, hideref=True)
for ref, x in (("R1", 8), ("R2", 10.5)):
    add(ref, *R6P, x, 46, 90, hideref=True)
# ESP32 decoupling + I2C pullups
for ref, x in (("C8", 33), ("C9", 35.5), ("C10", 38), ("C11", 40.5)):
    add(ref, *C6, x, 41.5, hideref=True)
add("R10", *R6P, 50, 41.5, 90, hideref=True); add("R11", *R6P, 52.5, 41.5, 90, hideref=True)
add("C7", *C6, 20, 8, 90, hideref=True)
add("C2", *C6, 84, 38, hideref=True); add("C5", *C6, 84, 41, hideref=True)
add("C15", *C6, 30, 44, hideref=True); add("C13", *C6, 33, 44, hideref=True)
# I2C expansion row along the bottom right
add("K6", SOCK[0], SOCK[1].format(n="1x04"), 56, 56, 90)
add("K7", SOCK[0], SOCK[1].format(n="1x04"), 70, 56, 90)
add("K8", SOCK[0], SOCK[1].format(n="1x04"), 84, 56, 90)
# mounting holes
for ref, (hx, hy) in zip(["H1", "H2", "H3", "H4"], [(4, 4), (89.8, 4), (89.8, 55), (4, 33)]):
    add(ref, "MountingHole", "MountingHole_3.2mm_M3", hx, hy)

W, H, r = 93.83, 59.24, 3; k = r * (1 - 1 / math.sqrt(2))
def edge(x1, y1, x2, y2):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(x1), pcbnew.FromMM(y1)))
    s.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(x2), pcbnew.FromMM(y2)))
    s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(pcbnew.FromMM(0.15)); b.Add(s)
def arc(sx, sy, ex, ey, mx, my):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_ARC)
    s.SetArcGeometry(pcbnew.VECTOR2I(pcbnew.FromMM(sx), pcbnew.FromMM(sy)),
                     pcbnew.VECTOR2I(pcbnew.FromMM(mx), pcbnew.FromMM(my)),
                     pcbnew.VECTOR2I(pcbnew.FromMM(ex), pcbnew.FromMM(ey)))
    s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(pcbnew.FromMM(0.15)); b.Add(s)
edge(r, 0, W - r, 0); edge(W, r, W, H - r); edge(W - r, H, r, H); edge(0, H - r, 0, r)
arc(0, r, r, 0, k, k); arc(W - r, 0, W, r, W - k, k)
arc(W, H - r, W - r, H, W - k, H - k); arc(r, H, 0, H - r, k, H - k)

def silk(text, x, y, size, bold=False):
    t = pcbnew.PCB_TEXT(b); t.SetText(text); t.SetLayer(pcbnew.F_SilkS)
    t.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y)))
    t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(size), pcbnew.FromMM(size)))
    t.SetTextThickness(pcbnew.FromMM(0.18 if bold else 0.12))
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); b.Add(t)
silk("MultiRF Dev Board", 70, 20, 1.2, True)
silk("Elektor 7-8/2026 replication", 70, 22.2, 0.7)
silk("nRF24", 78, 4.5, 0.8); silk("LoRa E77", 76, 22.5, 0.8)
silk("CC1101", 8, 29.5, 0.8); silk("GPS EWM108", 18, 41.5, 0.8)
silk("microSD", 12, 16.5, 0.8); silk("PROG", 8, 17.5, 0.7)
silk("OLED", 40, 8, 0.7); silk("BOOT/EN/BTN", 58, 7, 0.6)
silk("I2C  I2C  GPS", 70, 52.5, 0.7)

out = "/Users/barakaeli/Downloads/multirf-dev-board/hardware/kicad/multirf.kicad_pcb"
pcbnew.SaveBoard(out, b)
print(f"saved {W}x{H}mm,", len(b.GetFootprints()), "footprints")
