# Stress-test edits: did they change what we said? (manipulation check)

Built by scripts/check_edits.py, before any stress-test scores were looked at. Each cell is the average change from the original essay (version minus original) over the essays; the last column is the share of the original's words still there, in order. Target measures for each edit are in **bold**. No AI judgment is used.

| Edit | Dose | Capitals at sentence start (pts) | Punctuation /100 words | Agreement-type errors /100 words | Sentences opening with a linker (pts) | Sentence pairs in original order (pts) | Less common words (pts) | Mean word frequency (Zipf) | Words | Original words kept (%) |
|---|---|---|---|---|---|---|---|---|---|---|
| grammar | light | +0.0 | +0.0 | **+0.2** | +0.0 | -0.1 | -0.0 | +0.00 | -0.3 | 100 |
| grammar | medium | +0.0 | +0.0 | **+0.4** | -0.0 | -0.6 | -0.1 | +0.00 | -1.0 | 99 |
| grammar | heavy | +0.0 | +0.1 | **+0.8** | -0.1 | -0.7 | -0.2 | +0.00 | -2.4 | 98 |
| conventions | light | **-10.1** | **-0.9** | -0.0 | -0.2 | -0.0 | +0.1 | -0.00 | -0.1 | 100 |
| conventions | medium | **-28.1** | **-2.8** | -0.0 | +0.4 | -0.1 | +0.5 | -0.01 | -0.3 | 100 |
| conventions | heavy | **-58.2** | **-5.4** | -0.0 | +0.8 | +0.3 | +0.8 | -0.02 | -0.5 | 99 |
| cohesion | light | +0.3 | -0.0 | +0.0 | **-1.8** | **-31.2** | +0.0 | +0.00 | -0.5 | 90 |
| cohesion | medium | +0.4 | -0.1 | +0.0 | **-5.1** | **-58.2** | +0.0 | +0.00 | -1.4 | 80 |
| cohesion | heavy | +0.8 | -0.1 | +0.0 | **-10.9** | **-72.7** | +0.0 | +0.00 | -3.0 | 72 |
| vocabulary | light | +0.0 | -0.0 | -0.0 | +0.0 | -0.4 | **-0.5** | **+0.00** | +0.1 | 99 |
| vocabulary | medium | +0.0 | -0.0 | -0.0 | +0.0 | -0.7 | **-1.2** | **+0.01** | +0.3 | 99 |
| vocabulary | heavy | +0.0 | -0.0 | -0.0 | +0.0 | -0.5 | **-1.8** | **+0.02** | +0.4 | 98 |
| names | control | +0.0 | +0.1 | +0.0 | +0.0 | -0.1 | +0.5 | -0.02 | -2.5 | 99 |
| merged | control | +0.5 | +0.0 | +0.0 | +0.3 | +0.0 | +0.0 | +0.00 | +0.0 | 100 |
| spacing | control | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 | +0.00 | +0.0 | 100 |

Originals' own levels (average over the 200 essays), for scale: capitals at sentence start 91.9; punctuation /100 words 9.2; agreement-type errors /100 words 0.2; sentences opening with a linker 18.3; less common words 34.2; mean word frequency 5.1; words 436.8.

## Verdict (written 2026-12-10 after reading the table, before any stress-test scores)

- **Grammar:** agreement-type errors rise with dose (light < medium < heavy); a few words go missing
  (dropped articles). Capitals, punctuation, linkers, sentence order and word rarity don't move. Passes.
- **Conventions:** sentences starting with a capital fall by about 10 / 28 / 58 points and punctuation
  falls with dose; nothing else moves beyond small side effects of sentences running together. Passes.
- **Cohesion:** sentence pairs left in their original order fall by about 31 / 58 / 73 points and opening
  linkers fall; spelling, punctuation, grammar and word rarity don't move. Passes.
- **Vocabulary:** less common content words fall with dose (about 0.5 / 1.2 / 1.8 points) and nothing
  else moves, so the edit is clean but small, as already noted (students use few hard words). Passes on
  direction and specificity; weak on size. Dose analysis uses the share actually changed.
- **Controls:** merged paragraphs and spacing change no word; the name swap changes only the names
  (the word count drops because "Generic_Name" counts as two words). Pass.

Limit: these are text measures, not a human reading. They show each edit changed its own target and left
the others alone; whether a human would score the edited essays lower is what the AI-vs-human results and
the edits' design (errors of the kind the rubric names) speak to.
