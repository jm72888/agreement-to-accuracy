# From Agreement to Accuracy: code, analysis plan and results

Materials for Marks (2026), *From Agreement to Accuracy: Evaluating Five Large Language Models Against
Trained Essay Raters* (preprint). [Preprint link to be added.]

The study scores the ELLIPSE corpus (2,518 test essays, two identified human raters per essay) and a
500-essay PERSUADE 2.0 sample with five LLMs (Claude Haiku 5.5, Sonnet 5.5, Opus 5.5, Fable 5.2 and
Qwen 3.5 9B) and asks whether each model is as accurate as a trained human rater.

## What is here

| Folder | Contents |
|---|---|
| `paper/` | The paper (`paper.md` source, `paper.pdf`, `paper.html`) |
| `analysis-plan.md` | The analysis plan, fixed 2026-12-10 before the main scoring runs, with a dated log of every change |
| `rubric/` | The ELLIPSE and PERSUADE rubrics as given to the models |
| `scripts/` | All code: sampling, scoring, perturbation edits, analyses, figures |
| `data/samples/` | Essay IDs in each sample, with sample membership and weights. **No essay text** |
| `data/stress-key.csv` | Links each perturbation-test version ID to its original essay, edit and dose |
| `results/scores/` | Every model score for every essay scored, by essay ID (with token counts and cost) |
| `results/` | Analysis reports (`*-report.md`) and tables (`*.csv`) for each research question; figures in `results/figures/` |
| `results/memory/` | Memorization-check measures (the models' reproduced text is not included) |
| `results/batches.json` | Ledger of every API batch and its billed cost |

## Essay text is not included

No essay text is redistributed here: not the original essays, and not the edited (perturbation-test) or
corrected (error-correction test) versions. The original corpora are freely available from their authors,
both under CC BY 4.0:

- ELLIPSE: Crossley, S. A., et al. (2023). https://github.com/scrosseye/ELLIPSE-Corpus
- PERSUADE 2.0: Crossley, S. A., et al. (2024). https://github.com/scrosseye/persuade_corpus_2.0

Essays that a rater flagged as containing identifying information were excluded from every sample and do
not appear in these files.

## Reproducing the results

1. Download both corpora and place them as described in `scripts/prepare_samples.py` and
   `scripts/prepare_persuade.py` (paths under `data/ellipse/` and `data/persuade/`).
2. Python 3 with `pandas`, `numpy`, `scipy`, `statsmodels`, `matplotlib`, `wordfreq`, `markdown`,
   `python-docx`, `anthropic` and `ollama`. Qwen runs locally through Ollama.
3. The analysis scripts (`analysis_*.py`, `rasch.py`, `figures.py`) read the score files in
   `results/scores/` and need no API access. Rescoring with the Claude models needs an
   `ANTHROPIC_API_KEY` environment variable and incurs API charges.
4. Run each script from this folder, for example `python scripts/analysis_rq1.py`. Run
   `analysis_rq1.py` and `rasch.py` first: `analysis_rq6.py`, `analysis_rq7.py` and `figures.py`
   read their outputs. The other analysis scripts can run in any order.

## Terms used in the code

The code and reports were written before the paper's terminology was settled:

| In the code and reports | In the paper |
|---|---|
| grader | human rater |
| judge | model (LLM rater) |
| harshness | severity |
| stress test | perturbation test |
| skill | analytic trait |
| "as good as" | equivalent |
| "matched" calibration | equated calibration |
| registered calibration / "fit" | pre-specified (least-squares) calibration |

## Licence

- **Code** (`scripts/`): MIT License, see `LICENSE`.
- **Data, results and documentation** (score files, sample ID lists, tables, reports, figures, analysis plan): CC BY 4.0, see `LICENSE-DATA.md`. Reuse freely with credit.
- **Paper** (`paper/`): licence set where the preprint is posted.

## Repository

https://github.com/jm72888/agreement-to-accuracy

## Citation

Marks, J. (2026). *From agreement to accuracy: Evaluating five large language models against
trained essay raters* [Preprint]. [Link to be added.]
