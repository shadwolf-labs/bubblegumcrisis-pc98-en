# Decisions made while working unattended
(date, what, why, how to reverse)

- 2026-12-25: spellings the user had not approved yet (Wenly Kim, Bobstadter, Goedel, Raine; second table in GLOSSARY.md) were chosen to keep going.
  Reverse: search and replace in text/*.txt, run build.py.
- 2026-12-25: the English is stored by paragraph number (text/*.txt), not next to the Japanese, so no Japanese script gets into git.
  Consequence: scenes.py's grouping rules must not change, or the numbers move. Reverse: export with english.slots().
- 2026-12-25: portable nasm 2.16.03 from nasm.us unpacked in work/nasm (not installed, not in git), to rebuild english.asm. Reverse: delete the folder.
- 2026-12-25, **decided by the user**: the spellings in the second table of GLOSSARY.md stay as they are.
- 2026-12-25, **decided by the user**: the release does not contain the five old saves; its slots are empty.
- 2026-12-25: 特価 ("special price") labels became HOT / DEAL, because the two tiles stand side by side in some places and above each other in others.
  Reverse: other wording in lettering.py. Signs that are only squiggles were left alone.
- 2026-12-25: headlines are free, not literal: "Another Old Man Dies Alone", "What Is K2, Ruler of the Underworld?". Reverse: lettering.py.
- 2026-12-25: the credit stands on the first screen (below the maker's logo) and on the start menu, because the menu is skipped while there are no saves.
  Reverse: CREDIT part in build.py, paragraph 5 in text/1_office_intro.txt.
