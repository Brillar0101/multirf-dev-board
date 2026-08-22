# No-modules spec: MultiRF with the exact chips

The replication of the Elektor board (see `replication-notes.md`) keeps the four
RF modules the article uses. This revision removes them and designs around the
silicon inside each one, the same discipline as the no-modules UHF reader. Every
support circuit a module hid (crystals, matching networks, baluns, antenna
feeds) moves onto our board.

## Module to chip

| Elektor module | Bare chip used here | What we now carry ourselves |
|---|---|---|
| ESP32-S3-WROOM-1 | **ESP32-S3FN8** (QFN-56, flash in-package) | 40 MHz crystal + load caps, reset RC, straps, USB series R, 2.4 GHz pi-match + chip antenna |
| E77-900M22S | **STM32WLE5CCU6** (UFQFPN-48, SX126x radio on-die) | 32 MHz reference (TCXO on the E77), SMPS inductors, sub-GHz RF matching to an SMA, SWD/NRST |
| E01-2G4M27D | **nRF24L01+** (QFN-20) | 16 MHz crystal + load caps, IREF resistor, differential ANT1/ANT2 matching to an SMA |
| E07-M1101D | **CC1101** (QFN-20) | 26 MHz crystal + load caps, RBIAS, DCOUPL, RF_P/RF_N discrete balun and 433 MHz match to an SMA |
| EWM108-GN05 | **u-blox UBX-M10050-KB** (bare GNSS chip, substitution: the Ebyte module's internal chipset is not disclosed) | RF front end (SAW filter, antenna bias tee), backup supercap, TCXO |

The USB-C, LDO, microSD, I2C expansion, buttons, and LEDs were already
chip-level and carry over unchanged. The ESP32 GPIO net map stays exactly as
confirmed from the official repository, so firmware written for the module
version still fits.

## Honesty about the RF networks

Matching-network and balun component values are the chips' published reference
designs (TI DN010 for CC1101 at 433 MHz, Nordic's nRF24L01+ reference layout,
ST AN5457 for the STM32WLE RF front end, u-blox M10 integration manual). In
this revision they are placed with reference-design values and marked CONFIRM;
they must be checked against those documents, and ideally swept on a VNA,
before fab. The point of the exercise is exactly that these networks are now
ours to own instead of hidden inside a shielded can.

## What is gained and lost

Gained: the full RF design surface (four bands: 433 MHz, 868 MHz, 1.575 GHz,
2.4 GHz on one board), each radio's true cost in parts, and a board that
teaches matching, baluns, and multi-band isolation instead of module placement.

Lost: every module's FCC modular certification and proven shielded layout, the
E77's built-in TCXO calibration, and the GNSS module's tuned front end. For an
evaluation platform this trade is the entire point; for a product it would be a
recertification burden.
