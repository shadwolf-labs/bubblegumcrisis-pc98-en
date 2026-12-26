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
