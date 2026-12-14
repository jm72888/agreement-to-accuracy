# Stress-test edits: what each edit actually changed

Built by scripts/make_edits.py. Target share of sentences: light 10%, medium 30%, heavy 60%. 'Reached target' = essays where enough sentences qualified for the rule.

| Edit | Dose | Essays | Mean share of sentences changed | Reached target | Identical to original |
|---|---|---|---|---|---|
| grammar | light | 200 | 11% | 100% | 0 |
| grammar | medium | 200 | 30% | 100% | 0 |
| grammar | heavy | 200 | 60% | 100% | 0 |
| conventions | light | 200 | 11% | 100% | 0 |
| conventions | medium | 200 | 30% | 100% | 0 |
| conventions | heavy | 200 | 60% | 100% | 0 |
| cohesion | light | 200 | 10% | 98% | 4 |
| cohesion | medium | 200 | 29% | 97% | 4 |
| cohesion | heavy | 200 | 58% | 93% | 4 |
| vocabulary | light | 200 | 10% | 86% | 12 |
| vocabulary | medium | 200 | 22% | 55% | 12 |
| vocabulary | heavy | 200 | 31% | 20% | 12 |
| names | control | 24 | 0% |  | 0 |
| merged | control | 192 | 0% |  | 0 |
| spacing | control | 200 | 0% |  | 0 |

Versions to score: 2968 of 3016 built (versions identical to their original are not scored).

## Examples (first changed sentence of one essay per edit, heavy dose)

- **conventions:** lower case, punctuation removed; lower case, punctuation removed; lower case, punctuation removed; lower case, punctuation removed
- **vocabulary:** multiple -> many; multiple -> many; choose -> pick; due to -> because of; choose -> pick
- **cohesion:** sentences [0, 1, 2] reordered as [0, 2, 1]; sentences [0, 2, 3, 4] reordered as [4, 3, 0, 2]; sentences [1, 2] reordered as [2, 1]; sentences [0, 2, 5] reordered as [2, 0, 5]
- **grammar:** agreement: is -> are; agreement: are -> is; agreement: are -> is; modal: should feel -> should to feel
