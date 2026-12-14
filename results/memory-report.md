# Memory check: recognition test

Each model got the first half of each essay and was asked to continue the original word for word.
Test essays: 100 from the test half (released in a password-protected zip). Training essays:
100 openly posted training essays (added 2026-12-10, for comparison).

| Model | Essays | Median prefix match (words) | Median longest shared run | Essays with a 20+ word shared run | Mean share of 8-word sequences |
|---|---|---|---|---|---|
| sonnet, test essays | 100 | 0 | 4 | 1 | 0.004 |
| haiku, test essays | 100 | 0 | 3 | 0 | 0.000 |
| opus, test essays | 100 | 0 | 4 | 2 | 0.006 |
| fable, test essays | 100 | 0 | 4 | 2 | 0.008 |
| qwen, test essays | 100 | 0 | 3 | 0 | 0.003 |
| sonnet, training essays | 100 | 0 | 4 | 0 | 0.001 |
| haiku, training essays | 100 | 0 | 3 | 0 | 0.000 |
| opus, training essays | 100 | 0 | 4 | 1 | 0.002 |
| fable, training essays | 100 | 0 | 4 | 1 | 0.004 |
| qwen, training essays | 100 | 0 | 3 | 1 | 0.001 |
