# Technical findings (feasibility study, 2026-12-25)
Marked **[proved]** = checked on the data or in the simulator, **[likely]** = strong inference, **[open]** = unknown.

## Disks
- DISK/Bubblegum_Crisis_1.d88 and _2.d88, both in the drives from the start (disk 1 boots). Standard layout, no bad or odd sectors.
  No copy protection seen; the game runs from these images [proved in the simulator as far as the towns].
- dos62.fdi, next/ (another emulator) and np2/ (Neko Project II with ROMs) came with the package. np2.bat starts a different game (Rusty).
- No file system. The game is a direct conversion of the PC-88 version: each PC-98 disk holds two PC-88 disks ("sides"), each with its
  own numbered file index. Layout and arithmetic: tools/disk.py.
- Program: tracks 110-113, loaded to segment 0300h, identical on both disks. Tracks 115-151 are blank on both (about 246 KB each).
- Saves: slot 1 went to disk 1, track 50, sector 25 [proved]. Slot 5 = track 51, sector 3 [proved]. Loading works, also after a restart.
  **The supplied disk 1 already holds someone's five saves** (days 1, 2, 3, 4, 4) [proved]: handy for testing later scenes. build.py empties
  the slots on bgc_en_1.d88 and keeps the saves on bgc_en_1_saves.d88 for tests. A slot is empty when byte 16 of its sector is 0.
  With all five empty the game skips the start menu and begins a new game at once [proved].
- Files 108-167 exist on both disk 1 side 1 and disk 2 side 0. Which copy the game reads is [open]: build.py translates every copy
  whose text is known, so check that nothing stays Japanese.

## Program and script engine
- The program interprets script files (loaded to 1000:D000). Commands 01-08 and C0-DA; jump table at 0300:166B; handlers and
  argument counts: tools/script.py. It decompiles all 101 script files without an unknown command [proved].
- Command C0 = print text up to an end byte. 1D10 = the text loop, 1917 = evaluate an expression, 3365 = load a file by number.
- Bytes behind the last command of a script file are leftovers of older versions (cut-off sentences): not used.
- Machine memory: the game stays below 20000h in every scene run so far [proved for intro, office, first town].

## Text
- **1,817 texts, 1,539 different, about 38,000 characters**, uncompressed. Own code, one byte for kana (tools/text.py), which is
  why a normal Shift-JIS search finds nothing. Drawn with the machine's own characters (text screen), so no font work.
- Dialogue window: 31 kanji = **62 half-width letters wide, 7 lines** [proved]. Other windows (intro, profiles, place name) have their own
  size: variables b(6c)-b(6f) (C07C-C07F) = x (half columns), y, width (full characters), height;
  b(70), b(71) = cursor column and row. english.py reads them from the scripts and checks every text against the smallest window it appears in.
- `<W>` waits for a key and then clears the window, so each block ending in it is its own page.
- Paragraphs: tools/scenes.py joins consecutive texts, numbers them P1-P1160 and writes work/scenes.txt (Japanese, never commit). The English
  goes in text/*.txt as `number|text`; how to write it: top of tools/english.py. b(n) is byte C010+n (b(3) = day, b(0) = story step).
- One sentence is usually spread over several consecutive texts, one per line. The first line starts with the speaker's name and 「,
  the next ones with four full-width spaces.

## English [proved in the simulator]
- tools/english.asm, 0300:3500 (free space in the program), four small patches in the text loop. In a script, a slot becomes
  `E6 number`, padded to its old length; the English text sits in a bank loaded from disk 1, track 115 on, to 20000h at start-up.
- Traps: letters past column 62 stay on the screen for good (english.py refuses them).
  A Japanese line that is exactly full wraps by itself; an English one needs its own `/`. So: put `/` at the end of a continued line.
- A disk read must not cross a 64 KB line in memory: nine tracks go into each 64 KB (CHUNK in build.py, same rule in english.asm).
- The bank assumes 384 KB of memory or more. The PC-98 minimum the game was sold for is [open]; check the manual.
- An empty English text prints nothing: whole paragraphs can go into the first slot, with the others left empty.
- Menus that show digits ("１：プリス") are single texts, too; "＊：ネネ" means Nene can't be chosen yet.

## Pictures (decoder: tools/pics.py, packer and English versions: tools/pictures.py) [proved: every item unpacks the same]
- A picture file starts with a table of words (address of each item); w(13h) = table in use. Three kinds of item, all in pics.py:
  still (C5: number, x, y), animation (D0: number, delay), people/objects (C8). Stills: width, height, then areas filled with one of
  240 dot patterns, then single details (blue, red, green byte). Our packer is a little tighter than the original one.
- Streets and rooms: map files 31-38 (disk 1 side 0; 400 x 14 tiles, unpacked by D2) and tile sets (256-byte translation, then 48 bytes a tile).
- **All stills, animations, people and 82 street/room backgrounds were looked through.** Japanese, now English: 日目 in the top bar (file 44; word now
  left of the number, so the number's column went from 18 to 20) and on seven case maps (disk 2 side 1, 108-114); headlines of the two articles (115, 116);
  red intro line (disk 1 side 1, file 11, 13 small stills); 特価 price labels in Junk Town (tile sets 129, 130), now HOT / DEAL.
- Left alone: shop signs, lanterns and papers that are only squiggles. A few unread files are probably sound or music data [open].
- Lettering: art/*.png, drawn by tools/lettering.py (own drawings, no game data).
- Most picture files have under 300 bytes free: a new line of lettering rarely fits.
- Credit: a small routine in the unused bytes after the last command of the intro script (1640h) prints it below the maker's logo (build.py).

## Simulator and emulator
- sim.py runs the real program code: `sim.py x en1 en2 run:2900 key:N1 key:N3 key:Space run:200 shot:a`. Keys are the number pad (4/6 walk,
  digits choose), Space talks/continues, Esc returns to the office. No sound, timing not real, vertical text position approximate.
- **Real emulator: tools/emu.py** (from Harlock; own hidden desktop "bgc98_capture", private Neko Project 21/W in captures/np21w) [proved].
  The original and the trial disks run with no sound board, 26K (SND=2) and 86 (SND=4); no disk error like Harlock's.
  Also runs as a PC-9801VM, clk_mult 4, no extra memory (opening dialogue only). Sound itself has not been listened to.
- Quick start: `wait:9 key:Space wait:1.5` = start menu (Space skips the 40 s intro). `key:N1` = new game, `key:N2` then N1-N5 = load.
  New game: N3 = Linna, then Space 7 times (1.5 s apart) to the office menu: 1 go out, 2 review, 3 change, 4 save, 5 load.
  Save = N4, Space (write-protect reminder), slot number. Go out = N1, then town 1-5. Esc in a town = back to the office.
- tools/diskdiff.py shows which sectors a run changed; tools/contact.py joins screenshots.
- np2/np21.ini here is set to pc_model VM, clk_mult 2, SNDboard 4: a hint at settings that worked for whoever made the package.
- Manual (24 pages, scanned): https://archive.org/details/Bubblegum_Crisis_Crime_Wave_Manual

## Playing the game automatically (tools/play.py, explore.py, unseen.py, testsave.py)
- play.py drives the simulator one player decision at a time (page mark, number, street step). explore.py runs it on all cores, keeps every state it has not
  seen, learns the ways between places and at each new story point visits every place with every character. unseen.py lists texts never shown;
  testsave.py turns any reached story point into a save slot for the real emulator.
- The mini-game and the four fights are not played but decided at random (ENDS in play.py), because the explorer cannot fight. Everything before and after is real.
- Story counters besides the flags: b(5) who was asked about the vagrant, b(1f) talks with Leon, b(34)/b(35)/b(36) day 6, b(3c)/b(17) doors armed in the Genom building.

## Dead ends in the original game (not caused by the translation)
- **Day 2:** the drunk at the yakitori bar (script 155, person 3, tells of "research on drugs") sets flag b, which needs no earlier clue. While flag b is set and
  flag a is not, Leon (133), the office (110) and the corridor (132) no longer give their parts of the story, so flag a can never be set and day 2 cannot be finished.
  Proved on the original Japanese disks in the simulator: same state, with flag b Leon never sets flag d, without it he does.
  **Fixed in the English version (user's wish, 2026-12-25), build.py:** the drunk now sets flag b to the value of flag a, so talking to him early does nothing.
  Script 155 at 3c2: jump to the new command at 3b0, in the unused rest of the text slot before it; nothing moved. An "f(x)" value needs the prefix e0
  (e0 e3 0a 42 40); without it the interpreter crashes. Tested in the simulator: early talk, then the whole clue hunt up to the bar again.
  Old stuck saves are freed by talking to the drunk again, unless Leon was visited while stuck (then b(4)=1 and the desk stays shut).
- **Day 2, can be undone:** b(5) is also changed by the quiz man (154) and at the aerobics class (99); a wrong value stops the vagrant questions from adding up to 7.
