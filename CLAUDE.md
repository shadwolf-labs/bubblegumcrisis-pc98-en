# Bubblegum Crisis: Crime Wave (PC-98) translation - project guide

English fan translation of the PC-98 game *Bubblegum Crisis: Crime Wave* (Amorphous / Cross Media Soft, 1989), a side-view
adventure in Megatokyo with the four Knight Sabers. Translation only, not a port: it stays a PC-98 game.
Sister project: **..\Harlock PC-98** (finished first). Read its CLAUDE.md, NOTES.md ("Emulator") and docs/ for working method;
never edit that folder, copy what is needed. Its disk and BASIC tools don't apply: this game is machine code + a script engine.

**Read NOTES.md first**, then docs/PLAN.md. The feasibility study (2026-12-25) solved the formats, wrote the tools and has
English running in the game's own window in a simulator (tools/sim.py). Since milestone 1 it also runs in a real emulator (tools/emu.py).

## The user
- Not a programmer. Plain English, explain any jargon. Short reports; say clearly what you need from them.
- Decisions: the options, what each means for the game, and a recommendation with reasons.
- When they must do something: one step at a time, wait for them to confirm.
- Never claim something works without proof (screenshots, test runs); say what is a guess.
- Ask before anything that can't be undone (deleting, pushing to GitHub, publishing).

## Ground rules
- Never modify, move or rename anything in DISK/, np2/, next/ or the .bat files. Work on copies; test disks go to work/test/.
- Only translation-related changes. Must stay valid for a real PC-98: no emulator-only tricks.
- **Never move or resize anything in a script file.** Text goes to the bank (NOTES, "English"); slots keep their size. That is what
  keeps every jump address right. Moved addresses are a likely cause of the bugs in the old Macross PC-98 translation.
- Names from docs/GLOSSARY.md. "Translation by shadwolf-labs" on the title or start screen.
- Emulator automation stays invisible (hidden desktop, private emulator copy in captures/, never take focus), like Harlock's.
  Don't download PC-98 ROM files; the user has them (np2/ here, and the Harlock folder).
- Git: user shadwolf-labs, 344594856+shadwolf-labs@users.noreply.github.com. Commit after each working step. Never commit game data
  or anything extracted from it (DISK/, np2/, next/, *.d88, work/, captures/, ROM files, the full Japanese script).
- 1.0 was released on 2026-12-25 on the user's word (github.com/shadwolf-labs/bubblegumcrisis-pc98-en). **No further push, version or release until the user says so.**
- Release patches: smallpatch.py from ..\_patch tool (read CLAUDE_section.md there), one per disk, against the .d88 files in DISK/.

## Every task
- At the end, update docs/progress.md (finished, learned, didn't work, next step) without being asked.
- Working unattended: take the option most consistent with docs/PLAN.md, log it in docs/DECISIONS.md with how to
  reverse it, and move on.

## Tools (`python -X utf8 tools/X.py`)
extract.py (all dialogue -> work/script.tsv, work/unique.tsv) · build.py (English disks from text/*.txt -> work/test/) ·
english.py (reads, wraps and checks the English) · scenes.py (numbered paragraphs, work/scenes.txt) · sim.py (runs the game without an emulator; needs `pip install unicorn numpy pillow`) · english.asm / english.bin (our text
engine; nasm) · script.py (script decompiler) · text.py (text code) · disk.py (disks and file index) · game.py (paths) ·
emu.py (invisible emulator runs, screenshots) · pics.py (picture decoder, overviews) · pictures.py (English pictures, packer) · lettering.py (draws art/*.png) ·
play.py (plays the game in the simulator) · explore.py (plays everything on all cores) · unseen.py (texts never shown) ·
testsave.py (story points as save slots for the emulator) · verify.py (checks the built disks, run after every build) · contact.py (contact sheets) · diskdiff.py (changed sectors)
