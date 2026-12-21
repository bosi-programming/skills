# Q4 from the brag file

Read {BRAG_FILE}. Write to it only to add entries the user approved.

**Selecting entries**

- Keep an entry when the event it describes happened inside
  [{START}, {END}], by the date in the entry's text (`on 2026-10-15`,
  `merged 2026-10-16`), not the month heading (`2026/10`) above it.
- A sub-bullet counts on its own. Brag files nest new bullets inside older
  blocks, such as a tech call on 10-15 inside a block headed "Tech
  initiatives, state on 2026-10-09": take the in-range sub-bullet and leave
  the rest of that block out.
- An entry with no date in its text and no in-range PR or ticket behind it
  is out.
