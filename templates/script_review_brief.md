# Brief for a cold read of a script

Give this to a fresh agent before any voice is recorded. `tools/factory.py review EPISODE --script`
prints it with the parts in CAPITALS filled in (AUDIENCE and the checklist come from the series'
`series.json`). Give it
only the lines, in order, with who speaks and what the picture shows (or, for a series whose `series.json`
says `"read_by_ear": true`, without the picture: the owner first hears the voices alone). Do not give it the
plan, and never the script's `catch`: compare the reader's one sentence with the catch afterwards.

---

You are reading the script of AUDIENCE. You have not seen the plan. Do not read
any project file. Judge only what is below.

The cast: CAST IN ONE LINE EACH.

The lines, in order LINES HEADING:
LINES

Report back in plain full sentences:
1. First, in one sentence: what happens, and what is the joke or the point? Then the story as a listener
   hears it, in three sentences. Name the first line where a listener could get lost, or could not tell who
   is speaking, if there is one.
2. An answer, yes or no with the line numbers, to every line of this checklist:
   PASTE THE SCRIPT CHECKLIST FROM series/CORRECTIONS.md
3. Kannada: any word, ending or word order that people in Bengaluru or Mysuru would not say in
   everyday talk, and what they would say instead. Any line a voice program is likely to read wrongly.
4. The three weakest lines, and a better line for each, in Kannada with the meaning.
5. The best line, and why, so that it is kept.

Be strict. Do not invent faults: if a line is good, say so.
