# Progress

## 2026-12-25 Feasibility study
- Finished: see NOTES.md and milestone 0 in PLAN.md.
- Not done: nothing has been run in a real emulator; pictures not decoded; loading a save untested.
- Next: milestone 1.

## 2026-12-25 Milestone 1: real emulator
- Finished: emulator set up (tools/emu.py); original and trial English disks run with no board, 26K and 86: start menu, office, town, save.
  English saves reload after a restart (all three boards); the five old saves load on the English disks. Screenshots: captures/runs/s1-s4.png.
- Learned: Space skips the intro; disk 1 came with five saves; saving changes one sector and never touches our text bank.
- Not checked: the music by ear; the two English trial lines in the intro; whether disk 2 is read in the scenes run so far;
  fights, building interiors, endings; a machine with only 384 KB (the manual's text scan names no memory size that I could find).
- nasm and unicorn (simulator) are not installed on this computer; nothing in milestone 1 needed them.
- Git repository created on this computer only, nothing pushed.
- Next: milestone 2. The user approves the names; then the script in playing order.

## 2026-12-25 Milestones 2 and 3: first full English draft
- Finished: glossary, docs/SCENES.md, all 1,143 paragraphs in English, build by paragraph with automatic wrapping and width/height checks.
  Outside the text slots every one of the 101 script files is byte-identical to the original.
- Seen in the emulator: intro (most of it), opening scene, office menu, start of Central, loading all five saves, case review
  with both articles, ID cards, place names of days 1, 2 and 4 as far as visited.
- Fixed: a disk read crossing a 64 KB memory line damaged the text bank loading (the disk hardware can't do it). english.asm and build.py now
  avoid it, and the simulator stops if it ever happens again.
- Not seen on screen yet: most town and interior dialogue, hospital, radio show, fights, ending, credits, place names of the other days.
  The final build ran without a sound board; the build just before it (one prompt different) also ran with 26K and 86.
- Next: milestone 4 (pictures: intro line, "Day", the two article headlines, credit line), then the play-through.
