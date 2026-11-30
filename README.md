# instrument-tones

Single recorded notes of real instruments, ready for a sampler in a browser game.

- `<instrument>/<note>.ogg`: mono, 44.1 kHz, about one note every 3 semitones over the instrument's range (shift the nearest one by at most 1.5 semitones), leading silence cut, at most 6 s with a fade, peak -3 dB. `Cs4` means C sharp 4.
- `index.json`: one tone per line (`grep '"inst": "grand-piano"' index.json`). Fields: `id`, `inst`, `note`, `midi`, `file`, `sec`, `cents` (pitch measured against the note name), `faded`, `bytes`, `sha`, `src` (repo, commit and path of the recording), `licence`.
- `tones.py`: the cutter. Its top comment is the manual.

## Licence

Code: MIT (`LICENSE`). Samples: CC0-1.0, as released by their makers; each line of `index.json` names the source recording. Only recordings their owner released as CC0 or public domain are in here.

## Instruments

| id | Tones | Range | KB | What |
|---|---|---|---|---|
| `concert-harp` | 21 | E1 to F7 | 970 | concert harp |
| `glockenspiel` | 6 | G5 to C8 | 193 | glockenspiel, medium |
| `grand-piano` | 29 | As0 to Gs7 | 1619 | Steinway B, close, medium loud |
| `harpsichord` | 20 | D1 to C6 | 1077 | French harpsichord |
| `marimba` | 10 | F2 to C7 | 182 | marimba, medium |
| `pipe-organ` | 21 | C1 to C6 | 891 | pipe organ, loud stop |
| `tubular-bells` | 4 | C3 to As3 | 219 | tubular bells, loud (4 notes only in the source layer) |
| `upright-piano` | 13 | C1 to C7 | 523 | Yamaha upright, medium |
| `vibraphone` | 11 | F3 to E6 | 404 | vibraphone, hard mallets |
| `xylophone` | 8 | G4 to C8 | 90 | xylophone, medium mallets |

All from the Versilian Community Sample Library (`sgossner/VCSL`, CC0), commit `c1ea7bc`. Note names are the sounding pitch (the source names some instruments an octave low; corrected here and checked by the lowest strong partial).
