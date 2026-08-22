# MultiRF Dev Board (KiCad replication)

A KiCad 10 replication of the **MultiRF Dev Board** from Elektor magazine,
July & August 2026 (Vol. 52 No. 546, pp. 6-11, by Saad Imtiaz): a development
platform integrating six wireless technologies for side-by-side protocol
evaluation - Wi-Fi, BLE, ESP-NOW (ESP32-S3), LoRa 868 MHz (E77-900M22S),
nRF24L01P 2.4 GHz, CC1101 sub-GHz, plus GPS, microSD, OLED/Qwiic/Grove.

Redrawn for learning from the printed schematic and component list, with the
ESP32 GPIO net map confirmed against the official ElektorLabs hardware
repository, so no connection is guessed. `docs/replication-notes.md` holds the
full fidelity record: sources, the confirmed net map, PCB details
(93.83 x 59.24 mm, 4-layer Signal/GND/PWR/Signal), CONFIRM items, and
substitutions (none needed).

## Files

- `hardware/kicad/gen_flat.py` -> `multirf.kicad_sch` one-page A3 schematic.
- `hardware/kicad/gen_board.py` -> `multirf.kicad_pcb` placement board at the
  article's exact size, mirroring its RF placement strategy (2.4 GHz, 868 MHz,
  433 MHz, and 1.575 GHz kept apart; antennas at opposite edges).
- Generated from Python with embedded symbols; opens with no libraries;
  validated with kicad-cli.

## Honest status

Placement rev 0.1, not routed. The Ebyte stamp modules are represented by 2x05
socket rows with silk labels (no stock KiCad footprint); custom symbol pin
numbers for the E77/EWM108/TCR15AG33 are flagged CONFIRM against their
datasheets. This is a study replication of a copyrighted Elektor design; the
original hardware files are at github.com/ElektorLabs/MultiRF-Dev-Board.
