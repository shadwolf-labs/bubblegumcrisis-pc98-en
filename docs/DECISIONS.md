# Decisions made while working unattended
(date, what, why, how to reverse)

- 2026-12-25: spellings the user had not approved yet (Wenly Kim, Bobstadter, Goedel, Raine; second table in GLOSSARY.md) were chosen to keep going.
  Reverse: search and replace in text/*.txt, run build.py.
- 2026-12-25: the English is stored by paragraph number (text/*.txt), not next to the Japanese, so no Japanese script gets into git.
  Consequence: scenes.py's grouping rules must not change, or the numbers move. Reverse: export with english.slots().
- 2026-12-25: portable nasm 2.16.03 from nasm.us unpacked in work/nasm (not installed, not in git), to rebuild english.asm. Reverse: delete the folder.
