# instrument-tones

Single recorded notes of real instruments, ready for a sampler in a browser game.

- `<instrument>/<note>.ogg`: mono, 44.1 kHz, about one note every 3 semitones over the instrument's range (shift the nearest one by at most 1.5 semitones), leading silence cut, at most 6 s with a fade, peak -3 dB. `Cs4` means C sharp 4.
- `index.json`: one tone per line (`grep '"inst": "grand-piano"' index.json`). Fields: `id`, `inst`, `note`, `midi`, `file`, `sec`, `cents` (pitch measured against the note name), `faded`, `bytes`, `sha`, `src` (repo, commit and path of the recording), `licence`.
- `tones.py`: the cutter. Its top comment is the manual.

## Licence

Code: MIT (`LICENSE`). Samples: CC0-1.0, as released by their makers; each line of `index.json` names the source recording. Only recordings their owner released as CC0 or public domain are in here.

## Instruments

| id | Tones | Source |
|---|---|---|
| `grand-piano` | 29 (A#0 to G#7) | Steinway B, close microphones, medium loudness, from the Versilian Community Sample Library (`sgossner/VCSL`, CC0) |
