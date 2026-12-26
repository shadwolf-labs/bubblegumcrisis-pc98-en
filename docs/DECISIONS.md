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
- 2026-12-25: the automatic player decides fights and the mini-game at random (cheat flag in play.py, tools only; the game itself is unchanged).
- 2026-12-25: the Cadillacs' place is "hideout" for both Japanese words used. Reverse: text/*.txt.
- 2026-12-25: the credit "anime video series" became "the anime series" to stay centred. Reverse: paragraph 301 in text/1_office_intro.txt.
- 2026-12-25: the day 2 dead end of the original game was left as it is, because only translation changes are allowed; the user decides whether to fix it.
- 2026-12-25, **decided by the user**: the day 2 dead end (drunk at the yakitori bar) is fixed in the English version, the only change to the game itself.
  Reverse: remove the "drunk" lines in build.py and the (2, 0, 155) entry in verify.py. Mention it in the README.
- 2026-12-25, **decided by the user**: release, in the same form as the other games on GitHub. Version 1.0 and the repository name from PLAN.md were used.
  Reverse: the name can be changed in the repository settings, GitHub forwards the old address.
