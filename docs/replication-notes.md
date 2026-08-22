# Replication notes (fidelity check)

Source: Elektor, July & August 2026 (Vol. 52, No. 546), "MultiRF Dev Board" by
Saad Imtiaz, pages 6-11. Full schematic printed as Figure 3 (p. 8), component
list printed on p. 10, PCB details on p. 9. The article links the official
hardware repository (ElektorLabs/MultiRF-Dev-Board), which was used to CONFIRM
the exact ESP32 GPIO net mapping; nothing below is guessed.

## What the board is

A development platform integrating six wireless technologies for side-by-side
protocol evaluation: Wi-Fi, BLE, and ESP-NOW on an ESP32-S3-WROOM-1, LoRa
(868 MHz, Ebyte E77-900M22S over UART), nRF24L01P (2.4 GHz, Ebyte E01-2G4M27D
on SPI), and CC1101 sub-GHz FSK/OOK (Ebyte E07-M1101D on SPI), plus GPS
(EWM108-GN05), microSD logging, OLED/Qwiic/Grove I2C, buttons, and status LEDs.
Powered from USB-C through a Toshiba TCR15AG33 1.5 A LDO.

## Component list (as printed, p. 10)

R1, R2 4k7 (USB CC) . R3-R5 100R (SD series) . R6-R9, R12 1k (LED series) .
R10, R11, R13 10k (I2C pullups, EN pullup) . C1, C3, C15 4u7 . C2, C5, C8-C11
100n . C4 1u0 (LDO bias) . C6, C13 10u . C7 10n . C12 0.22 F (GPS backup
supercap) . C14 56p . L1 82nH . D1 SMF05C.TCT (USB ESD) . D2 CUHS20S30,H3F
(Schottky) . D3 PMEG2010ER,115 (GPS backup) . LED1/2/4/5 NCD0805R1 red, LED3
NCD0805G1 green . IC1 TCR15AG33,LF . MOD1 E77-900M22S . MOD2 ESP32-S3-WROOM-1 .
MOD3 EWM108-GN05 . AE1 GPS antenna 3-1478076-1 . J1, J2 pinheader 1x4 . K1
UJ20-C-H-C-3-SMT-TR USB-C . K2 E01-2G4M27D-SMA . K3 E07-M1101D-CC1101 . K4
MEM2085-00-115-00-A microSD . K5 pinheader 2x3 . K6, K8 Grove . K7 Qwiic .
SW1-SW4 SKRKAEE020.

## GPIO net map (confirmed from the official schematic)

| Net | ESP32-S3 pin | Goes to |
|---|---|---|
| SCK / MOSI / MISO | IO12 / IO11 / IO13 | shared SPI: K2, K3, and via R3-R5 to microSD |
| CSN2, CE | IO2, IO5 | K2 nRF24L01P |
| CSN1, GDO0 | IO6, IO7 | K3 CC1101 |
| SD_CS | IO8 | K4 microSD |
| SDA, SCL | IO9, IO10 | I2C: J1/J2 OLED, K6 Grove, K7 Qwiic (R10/R11 pullups) |
| GPS_RXD, GPS_TXD | IO17, IO18 | MOD3 GPS UART (also on K8 Grove) |
| LORA_RX, LORA_TX | IO47, IO48 | MOD1 E77 UART |
| LED_GREEN, LED_RED | IO14, IO21 | LED3, LED1 |
| BTN1, BTN2 | IO15, IO16 | SW1, SW4 (to GND) |
| IO0, EN, UART0_P/N | boot/reset/UART0 | SW2, SW3, and K5 PROG 2x3 |

LoRa status LEDs LED2/LED4/LED5 are driven by the E77's PB3/PB4/PB5 through
R7/R9/R12. GPS backup rail: D3 + C12 supercap into V_BCKP. GPS antenna path:
AE1 -> L1 82n bias tee, C14 56p, into RF_IN.

## PCB (as printed, p. 9)

93.83 x 59.24 mm, four layers: Signal / Signal-Ground / Power-Ground / Signal.
Placement separates the bands: nRF24 (2.4 GHz) above the LoRa (868 MHz) on the
right, CC1101 (433 MHz) and GPS (1.575 GHz) on the left, ESP32 central with the
OLED mounted above it, microSD on top. Antennas at opposite board edges to
reduce near-field coupling.

## CONFIRM items

- K2 IRQ pin: labeled in the original but not routed to a GPIO (left readable
  on the header). Replicated the same way.
- K3 GDO2: no net label found; left on the header, unrouted.
- IO4: a named spare net on the ESP32 in the original; purpose not stated.
- RESOLVED: E77-900M22S (30-pin STM32WLE stamp) and EWM108-GN05 (18-pin) pin
  numbers were extracted from the official ElektorLabs schematic symbols. The
  E77 net map there confirms PA2 = LORA_TX, PA3 = LORA_RX, PA0 = LORA_BOOT,
  PB3-PB5 = status LEDs, pin 14 = ANT, pin 28 = VDD, with NRST/SWDIO/SWCLK
  available for debug. A few pin names in that source carry import quirks
  (e.g. PB8 printed as PBS); normalized here.
- TCR15AG33 SOT package pin order still unverified against the Toshiba datasheet.
- K5 PROG pins 5-6 (3V3/GND assumed alongside IO0/EN/UART0), and J1 vs J2 OLED
  header duplication: confirm orientation against the original layout.

## Substitutions

None required: every part in the printed list is current (Ebyte modules, Toshiba
LDO, Alps SKRK buttons all purchasable in 2026).
