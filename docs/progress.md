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
- Prevented: a disk read crossing a 64 KB memory line could have failed on a real PC-98 (the disk hardware can't do it; no failure was seen in the emulator). english.asm and build.py now
  avoid it, and the simulator stops if it ever happens again.
- Not seen on screen yet: most town and interior dialogue, hospital, radio show, fights, ending, credits, place names of the other days.
  With 26K and 86 boards: only loading a save, office and Slums.
- All five towns open and return to the office cleanly. Place names are printed over the old one, so they are padded to 11 letters.
- Known flaw: the last letter of "Residential" touches the frame of the top bar; fix with milestone 4 (move its cursor from column 33 to 32).
- Next: milestone 4 (pictures: intro line, "Day", the two article headlines, credit line), then the play-through.

## 2026-12-25 Milestone 4: pictures
- Finished: all picture formats decoded, packer written, every Japanese picture found is now English; credit line; "Residential" no longer touches
  the frame; empty save slots; tools/verify.py (101 scripts same outside the texts, no unexpected sector changed).
- Seen in the emulator: credit, red intro line, top bar, maps of days 1-4, both headlines, start without saves, saving into an empty slot.
- Only checked as pictures drawn from the built disk: maps of days 5-7, HOT / DEAL labels.
- Didn't work: the credit as part of the logo picture (file too full).
- Next: milestone 5, play the whole game through in English.

## 2026-12-25 Milestone 5: the whole game played in English
- Finished: an automatic player (simulator) went from the first day to the end of day 7, ending, credits and music mode. About 1,530 text pieces and 1,820 screens
  reached; all new screens were read, none contains Japanese. The five fights were also run for real for a while (random key presses).
- Seen in the emulator: loads of days 1-7, office, towns, maps of days 2, 4, 5, 6, 7, clue pages, ID cards. Day 7 with no sound board, 26K and 86.
- Fixed: a cut-off line about changing characters, "hideout" now one word for the same place everywhere, a double space in "Good luck, Priss.",
  indents of the ID card list, a stray line break, one of Mackie's lines, an off-centre credit line.
- Found in the ORIGINAL game: on day 2 the story can get stuck for good (NOTES, "Dead ends"). Not changed; the user decides.
- Not checked: winning the fights by hand (the explorer decides them at random); ending and fights in the real emulator (only in the simulator); music by ear.
  Roughly 120 lines (mostly small talk) were never reached by the player; they passed only the automatic width and height check.
- Didn't work at first: directions learned under a wrong place name sent the explorer in circles; lift floors must count as separate places.
- Next: milestone 6, the user plays it and says what to change.
- Afterwards: the day 2 dead end fixed on the user's wish and tested in the simulator (NOTES, "Dead ends"). First try crashed (value one byte short), found by the test.

## 2026-12-25 Release 1.0
- Finished: README, eight screenshots from the emulator, one patch per disk (smallpatch.py; 53 KB and 17 KB, rebuilt and compared, also with xdelta3 alone),
  repository bubblegumcrisis-pc98-en. A fresh clone rebuilds the same disks without nasm.
- Learned: fight keys are Z and X (attacks), 8 jump, 2 duck, 4/6 move. The office is silent in the original; the street has music.
- Next: reports from players; the ending and the fights in a real emulator.
