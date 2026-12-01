# instrument-tones

Single recorded notes of real instruments, ready for a sampler in a browser game.

- `<instrument>/<note>.ogg`: mono, 44.1 kHz, about one note every 3 semitones over the instrument's range (shift the nearest one by at most 1.5 semitones), leading silence cut, at most 6 s with a fade, peak -3 dB. `Cs4` means C sharp 4.
- `index.json`: one tone per line (`grep '"inst": "grand-piano"' index.json`). Fields: `id`, `inst`, `note`, `midi`, `file`, `sec`, `cents` (pitch measured against the note name), `faded`, `bytes`, `sha`, `src` (repo, commit and path of the recording), `licence`. One-shots also carry `level`: the peak of the source file in dB (every cut is set to -3 dB, so `level` is what keeps a soft hit softer than a loud one: play a layer at its `level` minus the loudest layer's).
- `tones.py`: the cutter. Its top comment is the manual.

## Licence

Code: MIT (`LICENSE`). Samples: each line of `index.json` carries its own `licence` and names the source recording. Most are CC0-1.0 (the steel drum: the Unlicense, also public domain). **Six instruments are CC BY and need a credit wherever their tones are shipped**: `rhodes`, `wurlitzer`, `soprano-sax`, `choir-ah`, `choir-oo`, `music-box`; their lines carry `credit`, and `CREDITS.md` (made by `python3 tones.py --credits .`) lists every source with its licence and credit line. Three instruments (`solo-viola`, `solo-viola-pizz`, `soprano-sax-vib`) are from the University of Iowa Musical Instrument Samples: their rows say `Iowa-MIS`, which is not a formal licence but the page's own words, "may be downloaded and used for any projects, without restrictions"; no credit is asked, one is kept anyway. Nothing share-alike or non-commercial is in here.

## Instruments

No electric guitar, clean or driven: the owner does not want it (2026-12-01). Do not add one.

| id | Tones | Range | KB | What |
|---|---|---|---|---|
| `alto-recorder` | 9 | F4 to E6 | 395 | baroque alto recorder, sustained |
| `bass-drum` | 3 | one-shots | 64 | concert bass drum, 3 loudness levels |
| `bassoon` | 12 | As1 to Ds5 | 486 | bassoon, sustained |
| `celesta` | 12 | C4 to A7 | 499 | celesta, struck hard; a note every 4 semitones (C, E, Gs), top note A7 |
| `celesta-soft` | 12 | C4 to A7 | 566 | the same celesta struck softly |
| `cello-section` | 13 | C2 to F5 | 583 | cello section, sustained vibrato |
| `clarinet` | 10 | D3 to D6 | 442 | clarinet, long sustain |
| `concert-harp` | 21 | E1 to F7 | 970 | concert harp |
| `contrabass` | 10 | Fs1 to B3 | 401 | solo contrabass, bowed with vibrato |
| `crash-cymbals` | 4 | one-shots | 177 | clash cymbals, 3 levels and a short choke |
| `flute` | 10 | C4 to C7 | 405 | flute, sustained, no vibrato, soft |
| `french-horn` | 8 | C2 to C4 | 260 | french horn, sustained |
| `glockenspiel` | 6 | G5 to C8 | 193 | glockenspiel, medium |
| `grand-piano` | 29 | As0 to Gs7 | 1619 | Steinway B, close, medium loud |
| `harmonica` | 13 | C3 to C7 | 688 | chromatic harmonica (Hohner Super 64), C, E and G of each octave in the source |
| `harpsichord` | 20 | D1 to C6 | 1077 | French harpsichord |
| `hi-hat` | 6 | one-shots | 93 | hi-hat: pedal close, closed x3, loose, open |
| `kalimba` | 11 | B2 to B4 | 359 | kalimba (Kenya), tines up to 44 cents off the names |
| `marimba` | 10 | F2 to C7 | 182 | marimba, medium |
| `oboe` | 9 | As3 to F6 | 396 | oboe, sustained, loud |
| `ocarina` | 6 | A4 to C6 | 192 | ocarina, sustained |
| `piccolo` | 5 | G5 to G7 | 222 | piccolo, sustained (5 notes in the source) |
| `pipe-organ` | 21 | C1 to C6 | 891 | pipe organ, loud stop |
| `snare` | 7 | one-shots | 116 | snare: snares on x3, snares off x2, stick click, roll |
| `solo-violin` | 15 | G3 to C7 | 765 | solo violin, bowed with vibrato, loud |
| `soprano-recorder` | 9 | C5 to C7 | 383 | baroque soprano recorder, sustained |
| `suspended-cymbal` | 6 | one-shots | 315 | suspended cymbal: mallet x3, stick x2, bell |
| `tenor-sax` | 16 | Gs2 to E6 | 750 | tenor saxophone, no vibrato |
| `tom-high` | 3 | one-shots | 61 | high tom, stick, 3 levels |
| `tom-low` | 3 | one-shots | 62 | low tom, stick, 3 levels |
| `trombone` | 11 | As1 to F4 | 446 | tenor trombone, sustained |
| `trumpet` | 10 | F3 to C6 | 448 | trumpet, sustained, loud |
| `tuba` | 7 | As1 to As3 | 248 | tuba, sustained |
| `tubular-bells-2` | 9 | C4 to E5 | 450 | tubular bells, second set, loud |
| `tubular-bells` | 4 | C3 to As3 | 219 | tubular bells, loud (4 notes only in the source layer) |
| `upright-piano` | 13 | C1 to C7 | 523 | Yamaha upright, medium |
| `vibraphone` | 11 | F3 to E6 | 404 | vibraphone, hard mallets |
| `viola-section` | 12 | C3 to D6 | 603 | viola section, sustained vibrato |
| `violin-section` | 10 | G3 to D6 | 483 | violin section, sustained vibrato |
| `xylophone` | 8 | G4 to C8 | 90 | xylophone, medium mallets |
| `timpani` | 10 | D2 to Gs3 | 326 | timpani, medium hit, named by measured pitch |
| `bongos` | 4 | one-shots | 40 | high and low bongo, open and muted |
| `conga` | 3 | one-shots | 33 | conga, quinto, tumba, open hit |
| `darbuka` | 4 | one-shots | 42 | darbuka, 4 strokes |
| `frame-drum` | 4 | one-shots | 56 | large and small frame drum, open and muted |
| `cajon` | 3 | one-shots | 27 | cajon, 3 strokes |
| `claps` | 4 | one-shots | 28 | group clap x2, solo clap x2 |
| `shaker` | 3 | one-shots | 24 | small shaker: down, up, slap |
| `tambourine` | 3 | one-shots | 64 | tambourine: hit, shake, roll |
| `triangle` | 3 | one-shots | 137 | triangle: open, muted, roll |
| `cowbell` | 3 | one-shots | 29 | cowbell: open, muted, second bell |
| `claves` | 2 | one-shots | 22 | two pairs of claves |
| `woodblock` | 4 | one-shots | 40 | woodblock, 4 clicks |
| `guiro` | 3 | one-shots | 57 | guiro: tap, fast and slow scrape |
| `cabasa` | 2 | one-shots | 18 | cabasa: hit, rub |
| `agogo` | 2 | one-shots | 33 | agogo bells, high and low |
| `nylon-guitar` | 19 | Cs2 to C6 | 507 | Spanish classical guitar, nylon strings |
| `steel-guitar` | 15 | E2 to B5 | 373 | steel-string acoustic guitar (Martin HD28) |
| `electric-bass` | 12 | E1 to Ds2 | 362 | electric bass (Yamaha RBX), finger; one octave recorded, shift the top tone up to A2 |
| `ukulele` | 13 | C4 to C6 | 314 | tenor ukulele |
| `ukulele-strokes` | 2 | one-shots | 12 | ukulele body tap and muted strum (chuck) |
| `accordion` | 17 | B2 to G5 | 503 | button accordion (Hohner), two reeds tuned 25 cents apart, looped |
| `banjo` | 12 | Ds2 to B4 | 138 | 6-string guitar banjo; notes ring 0.4 to 1.4 s |
| `sitar` | 23 | C2 to G5 | 1268 | sitar, single plucked notes with the buzz of the bridge |
| `steel-drum` | 24 | C4 to B5 | 480 | steel pan, hand-made in Trinidad, every note, medium loud |
| `mandolin` | 12 | G3 to E6 | 177 | **modelled, rough**: no recording, a string model (`model-tones.py`); heard as an FM bell, not as a mandolin. Not for songs yet |
| `koto` | 13 | C3 to C6 | 305 | **modelled, rough**: heard as a synth bell or celesta. Not for songs yet |
| `shamisen` | 12 | C3 to A5 | 159 | **modelled, rough**: heard as a pulse-wave synthesizer, retro. Not for songs |
| `solo-cello` | 17 | C2 to C6 | 850 | solo cello, bowed, sustained, medium loud, looped |
| `solo-cello-pizz` | 13 | C2 to C5 | 306 | solo cello, plucked; notes ring 0.7 to 6 s |
| `alto-sax` | 11 | Cs3 to G5 | 578 | alto saxophone, loud, condenser microphone, looped |
| `erhu` | 7 | D4 to Gs5 | 219 | erhu, long bowed notes with vibrato, 2 to 3 s |
| `bagpipe` | 12 | G4 to G5 | 915 | bagpipe chanter (pipe in G), every note, looped |
| `bagpipe-drone` | 2 | G2, G3 | 134 | the bagpipe's two drones, looped |
| `voice-ooh` | 4 | B2 to A4 | 152 | male voice singing "ooh", looped |
| `sleigh-bells` | 2 | one-shots | 63 | sleigh bells: hit, shake |
| `gong` | 3 | one-shots | 201 | gong, 3 loudness levels, 8 s |
| `mark-tree` | 2 | one-shots | 151 | mark tree, rising and falling sweep |
| `vibraslap` | 2 | one-shots | 74 | vibraslap x2 |
| `kit-kick` | 3 | one-shots | 43 | drum kit (jazz house kit, sticks, mid mics): kick, 3 loudness layers |
| `kit-snare` | 5 | one-shots | 75 | kit snare: centre hit x3 layers, rimshot, cross-stick |
| `kit-hat` | 7 | one-shots | 141 | kit hi-hat: closed x3 layers, half open, open x2, pedal |
| `kit-tom-high` | 3 | one-shots | 54 | kit high tom, centre hit, 3 layers |
| `kit-tom-low` | 3 | one-shots | 81 | kit low tom, centre hit, 3 layers |
| `kit-ride` | 4 | one-shots | 138 | kit ride: bow x2 layers, bell x2 |
| `kit-crash` | 3 | one-shots | 122 | kit crash, 3 layers |
| `rhodes` | 15 | F1 to C7 | 365 | Rhodes electric piano (Mark I type), medium-hard layer, notes ring 1.6 to 4.5 s. **CC BY 4.0: credit needed** |
| `wurlitzer` | 17 | A1 to Gs6 | 290 | Wurlitzer EP200 electric piano, f and mp layers mixed as the source has them, retuned by its sfz. **CC BY 3.0: credit needed** |
| `soprano-sax` | 12 | Gs3 to E6 | 481 | soprano saxophone, loud, no vibrato, looped. **CC BY 4.0: credit needed** |
| `music-box` | 15 | Gs4 to Gs6 | 391 | crank music box, the two octaves of A flat major only (no D, E, Fs, A, B), each note rings 1.8 to 4 s. CC BY: credit needed |
| `choir-ah` | 17 | As2 to Fs5 | 754 | mixed choir singing "ah", basses below C4 and sopranos from C4, medium loud, looped (3 to 10 singers a note, so a tone is spread about 30 cents). **CC BY 4.0: credit needed** |
| `choir-oo` | 17 | As2 to Fs5 | 746 | the same choir singing "oo". **CC BY 4.0: credit needed** |
| `solo-viola` | 16 | C3 to A6 | 548 | solo viola, bowed with vibrato, loud; 7 of the 9 notes up to C5 looped, notes above last 2 to 2.4 s. Iowa MIS |
| `solo-viola-pizz` | 13 | C3 to C6 | 208 | solo viola, plucked, loud; notes ring 0.85 to 4 s. Iowa MIS |
| `soprano-sax-vib` | 10 | Gs3 to B5 | 403 | soprano saxophone with vibrato, loud, 3 s notes, 7 looped. Iowa MIS |

Keys, mallets, harp and kalimba are from the Versilian Community Sample Library (`sgossner/VCSL`, CC0), commit `c1ea7bc`; strings, brass and orchestral woodwinds from VSCO 2 Community Edition (`sgossner/VSCO-2-CE`, CC0), commit `4403009`, sustained notes cut to 4 s with a fade. Note names are the sounding pitch (the source names some instruments an octave low; corrected here and checked by the lowest strong partial).

Timpani files in the source carry no note name: each was named by its measured pitch (the lowest strong partial that has a fifth above it), `cents` is the distance to that name, up to 42. Hand percussion is one-shots like the drums.

Drums are one-shots named by the hit (`snare/hitsn-v5.ogg`; `v` is the loudness layer of the source, higher is louder). Every file is set to the same peak, so the player scales a soft layer down itself.

Sustained tones carry `loop: [start, end]` (samples) and `seam` in `index.json`: play to `end`, jump back to `start`. `seam` under 0.15 is a clean jump (winds, brass, contrabass). Over 0.3 (the three string sections, pipe organ, some solo violin notes) the jump is heard: cross-fade about 0.2 s across it instead.

Sources other than VCSL and VSCO 2 CE (each CC0, licence file or sfz header read): `freepats/spanish-classical-guitar`, `freepats/electric-bass-YR`, `freepats/ukulele1`, `freepats/button-accordion-HN`, `sfzinstruments/Discord-SFZ-GM-Bank` (instrument `026` only). The accordion and ukulele recordings are out of tune as recorded and their sfz files say by how much (`tune`): that correction is baked into these files. The accordion sounds an octave below its file names, as its sfz maps it, and it has two reeds about 25 cents apart: the slow beat in a held note is the instrument. Its loop points come from the source's sfz.

Added later: `sfzinstruments/ganjo` (CC0, LICENSE.md), `sfzinstruments/Discord-SFZ-GM-Bank` instrument `105` (CC0, sfz header and its readme), `sfzinstruments/jlearman.SteelDrum` (the Unlicense, public domain: its rows say `Unlicense`). The banjo was recorded 11 to 54 cents sharp and the sitar 10 to 27 cents sharp on most notes, with no correction in their sfz files: each tone more than 10 cents off was moved to its note by resampling, and its row carries `tuned` (cents moved). The steel pan keeps its own tuning (up to 24 cents off, see `cents`).

Added in TN6c (each CC0, LICENSE file read): `sfzinstruments/karoryfer-bigcat.cello` (`6fd75fb`), `sfzinstruments/karoryfer.weresax` (`a4d756b`), `sfzinstruments/aliexpress-erhu` (`6615047`), `freepats/bagpipe` (`496f2f6`), `NeoSoundFonts/SimonePiervergili-VoiceOohs` (`19f6734`). The cello's file names are an octave below the sound and the erhu's an octave above it (`low` 2.0 and 0.5 down the column): the names here are the sounding pitch. The bagpipe is 30 to 50 cents flat as recorded and its sfz says so (`tune`): baked in. Bagpipe and voice loops are the source's own; the voice files are 48 kHz and their loop points were scaled to 44.1 kHz. The voice has 4 recorded notes, a fourth to a fifth apart: a note between them is a tone moved up to 3.5 semitones. Only the erhu's D4 is long enough to loop; the other six play once, 2 to 3 s.

Added in TN6e (CC BY, LICENSE file of each read; changes made: cut to single notes, mono, 44.1 kHz, peak set, ogg; retuned where its sfz says; loops found here): `sfzinstruments/jlearman.jRhodes3c` (`a61459a`, CC BY 4.0 for handing the samples on), `sfzinstruments/GregSullivan.E-Pianos` (`8c3e581`, CC BY 3.0), `sfzinstruments/MTG.SoloSax` (`b494d25`, CC BY 4.0, from Freesound packs by MTG), `thepok/epic-choir` (`38df98f`, CC BY 4.0, derived from VocalSet; its samples are not in the git tree: release `v1.0`, the S and B zips).

Added in TN6f (CC0, the pack's own `_readme_and_license.txt` read: all 25 sounds Creative Commons 0): Freesound pack 6166 "Celeste Samples" by stamperadam, https://freesound.org/people/stamperadam/packs/6166/ (downloaded 2026-12-01; `src` says `p6166` where other rows have a commit). **The pack's file names are not the sounding notes**: `c2` to `e4` sound two octaves higher (C4 to E6), every `g` is a G sharp (Gs4, Gs5, Gs6) and `g5` is A7 39 cents flat; each file was renamed by its measured strongest partial before cutting, so `cents` is the distance to the sounding note. The top four are 24 to 41 cents off (kept: a celesta's top bars are short and no closer recording exists). Every file carries a 12 Hz rumble (up to the level of the note in `c5`), removed with a 60 Hz high-pass before cutting. The 0.14 s mechanism noise (`mech`) was not cut. A note every 4 semitones means a shift of up to 2 semitones.

Added in TN7b (CC BY 4.0, the pack's own `_readme_and_license.txt` read: all 15 sounds Attribution 4.0): Freesound pack 11206 "Music Box Samples" by UbikPhonik, https://freesound.org/people/UbikPhonik/packs/11206/ (downloaded 2026-12-01). Changes made: 48 kHz to 44.1 kHz, 220 Hz high-pass (five files carry a 120 Hz hum up to a quarter of the note's level), leading silence cut, peak set, ogg. The pack numbers its octaves 1 to 3 from the box's lowest note; the sounding notes are Gs4 to Gs6 (measured, each file named by its strongest partial), cents -19 to 14. `Ds6` shows `low` 0.67: a neighbouring tooth (Gs5) rings along in the recording.

Added in TN6g (University of Iowa Musical Instrument Samples, Lawrence Fritts, https://theremin.music.uiowa.edu/MIS.html, the 2012 single-note stereo files, downloaded 2026-12-01; `src` says `uiowa-ems/MIS@2012` and the file name). The page says the recordings "may be downloaded and used for any projects, without restrictions": that is permission in plain words, not a CC0 dedication, so the rows say `Iowa-MIS` and keep a credit line. Changes made: stereo to mono, leading silence cut, at most 4 s, peak set, ogg; a tone more than 10 cents off was moved to its note (`tuned`: the viola was 14 to 29 cents flat on six bowed notes); loops found here. Left out after measuring: soprano sax D6, Eb6 and E6 (58 to 73 cents flat, with and without vibrato), plucked viola above C6 (the pitch is under the body's 260 Hz thump) and the A-string takes of plucked Eb5 and Gb5 (a semitone off: the D-string takes are used). The plucked notes show `low` under 1 from Ds4 up: that is the same 260 Hz body resonance, not an octave error.

Added in TN7 (2026-12-01): `mandolin`, `koto`, `shamisen` are not recordings. No free recording was found, so `model-tones.py` makes them: a plucked string model (delay line, loss filter) through a few body resonances and a small room. Their rows carry `modelled: true`, `rough: true` and `heard` (what a listening model said of an eight-note phrase, not told what it was). **All three were heard as synthetic and none as a plucked string; the shamisen as retro. Do not use a `rough` tone in a song.** They are kept so the next attempt starts from numbers, and are replaced the day a CC0 recording is found.
