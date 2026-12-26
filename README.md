# Bubblegum Crisis: Crime Wave (PC-98) — English Translation

An English fan translation of *Bubblegum Crisis: Crime Wave* (バブルガムクライシス CRIME WAVE, Amorphous / Cross Media Soft, 1989) for the
NEC PC-98, by **shadwolf-labs**. A side-view detective adventure in the MegaTokyo of 2033, with a few action fights: Priss, Nene, Linna
and Sylia of the Knight Sabers follow a trail of murders, a new drug and Genom's latest weapon over seven days.

**Also known as:** Bubblegum Crisis, Bubble Gum Crisis, BGC Crime Wave. **Platform:** NEC PC-98 (PC-9801 / PC-9821).

**Current version: 1.0** (25 December 2026). Download it from [Releases](../../releases/latest).

## Screenshots

![The title in the opening](screenshots/title.png)
![Priss's profile](screenshots/priss.png)

![The opening scene](screenshots/opening.png)
![The first meeting](screenshots/meeting.png)

![Following the trail](screenshots/office.png)
![Asking around in Central](screenshots/street.png)

![The case review](screenshots/case_map.png)
![A newspaper clue](screenshots/article.png)

## Translated

- The whole story: opening, office meetings, every conversation in the five districts, fights, ending and credits
- All menus, clues, ID cards, save and load screens, and error messages
- The pictures with Japanese writing: day display, case review maps, newspaper headlines, the warning in the opening, shop labels
- A credit line on the first screen

Names follow the English releases of the anime (Priss, Linna, Nene, Sylia, Boomer, Genom). Not translated: shop signs and papers that are
only squiggles in the original too.

## Also fixed

One thing goes a little beyond translation:

- **Day 2 can no longer get stuck.** In the original, talking to the drunk at the yakitori bar before finding the clue about the vagrant
  blocks the story for good. In the English version he can be talked to at any time.

## Patching

Each disk has its own patch.

| Your disk image | Patch |
|---|---|
| `Bubblegum_Crisis_1.d88` | `Bubblegum.Crisis.Crime.Wave.PC-98.Disk.1.English.1.0.xdelta` |
| `Bubblegum_Crisis_2.d88` | `Bubblegum.Crisis.Crime.Wave.PC-98.Disk.2.English.1.0.xdelta` |

Apply them with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher) or another xdelta patcher. Your file names may differ; the
checksums are what counts. The game writes its saves to disk 1, so an image you have played on will not match. The matching disk 1 has five
old saves on it; the English disk starts with five empty slots.

Checksums before patching:

| Disk | Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|---|
| 1 | 1,086,448 | 177D4DDA | b4212b363e3574fdde0052eb0ae64e77 | a05c3f1c2eed25e53a7515cf6fdef759d6d1b880 |
| 2 | 1,086,448 | A433BBD7 | b7a6e64c0e1a141d404951fad6a82a70 | 0ecd62301fb6104062e9304b2dcc1483e663ee5d |

After patching (English 1.0):

| Disk | Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|---|
| 1 | 1,086,448 | C8D17C0C | 1b52340ae06fd7f5514ac9e5f7513080 | 2593c8b0ec8c2b5dcaed15ee091a2e2776d40a2b |
| 2 | 1,086,448 | CA23B891 | f15924c463b5d324fc546e55eeafce42 | 1b0281ea2d35590df676565f17e4eb076171934e |

## Playing

Put disk 1 in drive 1 and disk 2 in drive 2, and start the machine. Space skips the opening.

| Key | Exploring | Fighting |
|---|---|---|
| Number pad 4 / 6 | walk left / right | move left / right |
| Number pad 8 | up, through a door | jump |
| Number pad 2 | down | duck |
| Space | talk, look, turn the page | |
| Z / X | | two different attacks |
| Esc | back to the office | |
| Number pad 0–9 | choose from a menu | |

Walking and menus need the **number pad**.

- **In the office:** 1 go out, 2 review the case (map and clues), 3 change character, 4 save, 5 load.
- **Change character.** Some people only talk to one of the four. If you are stuck, try another Knight Saber.
- **Talk twice.** Many people say something new the second time.
- **On day 1 the menu shows `*: Nene`.** She is missing, so you can't choose her yet.
- **Save often,** above all before a fight.
- The office is silent in the original too; the music starts on the street.

## Notes

- Tested in Neko Project 21/W without a sound board and with the PC-9801-26K and PC-9801-86 boards. Not yet tested on a real PC-98.
- The whole story was played to the ending by an automatic player in a simulator, which skipped the fights. The fights run, but have not
  all been won by hand, and the ending has not yet been seen in an emulator.
- Some names have no known English spelling and are our best reading: Wenly Kim, Dr. Bobstadter, Dr. Goedel, Dr. Okada.

Reports are welcome in [Issues](../../issues).

## Building from source

The tools in [`tools/`](tools/) rebuild the translation from your own copy of the game (Python 3, NumPy, Pillow; nasm is optional). No disk
images are included in this repository. Put the two images as `Bubblegum_Crisis_1.d88` and `Bubblegum_Crisis_2.d88` in a folder `DISK`, then run
`python -X utf8 tools/build.py` and `python -X utf8 tools/verify.py`; the English disks appear in `work/test/`. The texts are in
[`text/`](text/); [`NOTES.md`](NOTES.md) describes the game's formats.

## Credits

Translation and tools by shadwolf-labs.

*Bubblegum Crisis* © Artmic / Youmex, game by Amorphous / Cross Media Soft 1989. This is an unofficial fan translation; it contains no disk
images or ROMs.
