<!-- Title: [T-2700] Source fix: 1,547 recordings that NOAA names S9, April to June 2020, are recordings of S7 from summer 2018 -->
Stands alone. Related: #2666, #1765.

## One claim

- **ID:** T-2700, source fix.
- **Owner:** @abarsegov.
- **Agent:** Claude Code read the archive's own note on one disc, found the same trains of clicks under two names, and then compared the sound of all files of the 19 deployments by the checksum in their headers.
- **Type:** correction of a source.
- **After this PR a reader should believe:** in the deep Gulf of Mexico recordings of NOAA (SRHGOM), the files of S9 from 2 April 2020 on must not be used as recordings of that place and time. They are S7 from 11 June to 23 September 2018, in mixed order: 203 stretches that each run back hour by hour. True times come from the list, never from turning the block round.

No discovery changes and the progress bar stays.

## Evidence

- **Data:** the first 42 bytes of all 74,482 FLAC files of the 19 deployments. They hold the length and the MD5 of the decoded sound.
- **Result:** both agree in 1,547 pairs, all between `dep01_s7` and `dep04_s9`. No other sound is stored twice. The files themselves differ in name, size and file checksum, so comparing file checksums finds nothing.
- **Independent hint:** the archive's note on this disc says that its times were made up again after a rescue, "Maybe data was recovered from a previous deployment? Do not trust data after 2020-04-02!"
- **Why it matters:** a split by date that has S7 of 2018 on one side and S9 of 2020 on the other has the same sound on both.
- **Order (corrected after review):** in the order of the names of 2020, 1,344 of 1,546 steps go back by about one hour, 142 further back and 60 forward, by up to 101 days. Turning the whole block round is wrong by 38 days for the middle file. @crimeacs and @DenisSergeevitch found this.
- **Other archives, corrected after review:** ADEON and AEON, on which many findings rest, 3,674,458 FLAC and 791,035 WAV files. We found no recording that passes for another place or time. The [program](https://github.com/abarsegov/whales2human/blob/claude/repeated-recordings/experiments/repeated-recordings/east.py), its [output with the count of every folder](https://github.com/abarsegov/whales2human/blob/claude/repeated-recordings/experiments/repeated-recordings/east-coast.txt) and the [list](https://github.com/abarsegov/whales2human/blob/claude/repeated-recordings/experiments/repeated-recordings/east-coast.csv) are included. No file lacked a length or checksum.
- **What our first version got wrong there:** it spoke of all files and had compared the FLAC files only. The WAV files are now compared with each other by length and first samples, and with FLAC in a sample of 1,792 whole files. **The rest of WAV against FLAC is not checked.** A copy at another sampling rate or cut elsewhere would escape too.
- **Files without sound:** 444 at 512 kHz. In 439 every sample is 0, in the other five, of two recorders, every sample is 192. 49 more recordings lie in two folders under one name.
- **Checked by another program:** @crimeacs compared 60 pairs drawn at random, 60 agree. @DenisSergeevitch found all 295 click trains of the late S9 files in the listed S7 files.
- **Pinned bytes, added after the review of 25 December:** `first-42-bytes.csv` has the SHA-256 of the first 42 bytes of all 3,094 files of the pairs and of the 542 FLAC files listed for ADEON and AEON. `python3 pins.py check` fetches them again and compares, half a minute.
- **Who is touched:** our own test in #2666, whose four verdicts stay the same without these files, and 7 stretches that @crimeacs had set aside for the test of a click detector. **And the hour table of T-2802 by @boris-timofeenko**, which we had missed until the review of 15:40 UTC on 25 December. Its programs, run again without the 1,547 files, give -1% (-14 to +12) for the planned vote, before -2% (-15 to +12), still failed. S9 over 1,526 m goes from +53% to +74%, all places of 1,375 m and deeper from +12% to +13%. The votes of T-2802 on raw sound stop on 1 April 2020 and are not touched.
- **Weakest point:** in the Gulf archive twelve files have no length or checksum in the header and were not compared. Four files of S9 on 2 April 2020 have no twin, and the note does not trust their time either.
- **Sources:** SRHGOM, SADEON and S-AEON in SOURCES.md. No audio included.
- **Replay:** `experiments/README.md#t-2700-recordings-stored-twice`, one command, six minutes, no packages. For ADEON and AEON a quick check of two folders takes one minute, everything about an hour. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
