# Analysis plan: is an AI judge better than a trained human grader?

Draft 2, 2026-12-10 (draft 1: 2026-12-09). **Status: approved by the host and locked, 2026-12-10.**
This is the pre-registration. It was written before any AI scoring happened. Any later change gets
logged in `process.md` with the date and the reason, and marked in this file.

**What changed in draft 2 (host, 2026-12-10):** a second literature check found close overlaps (see
section 2), so the study now leads with the two parts nobody has done. Halo, prompting conditions and
fairness become supporting results. The lean budget was adopted: "reason first" is cut, and Opus,
"with examples" and PERSUADE are shrunk to 500 essays. The edit tests grow into a light/medium/heavy
stress test and a reusable kit.

**Added 2026-12-10 (host):** Fable 5.2 as a fifth AI judge, at the same scope as Opus, and a shared
"core set" that every model scores, so all head-to-head comparisons use the same essays.

---

## 1. The question

**Is an AI judge better than a trained human grader, and does it respond to the right things?**

Two main contributions:

- **A. The AI among the graders.** ELLIPSE names which of 27 trained graders gave each score. We put
  each AI judge on the same scale as every one of them, and measure its accuracy against a true score
  built from the graders with each one's harshness and noise removed. The question isn't "does the AI
  agree with a human?" but "is it closer to the truth than a trained human, and which humans does it
  beat?"
- **B. The stress test.** We edit essays by rule in ways where we know the right answer. Making a
  skill worse should lower that skill's score, more so as the edit gets heavier. Changes that
  shouldn't matter should leave the score alone. This is packaged as a reusable kit that works with
  any rubric and any AI judge (`judge-stress-test-kit.md`).

Supporting results: consistency, halo, fairness, model size (Haiku, Sonnet, Opus, Qwen), and whether
example essays or calibration help.

## 2. Why this study is new

What's already done (details in `literature-notes.md`):
- **Agreement and harshness on ELLIPSE:** open models agree weakly with humans on the overall score
  (QWK 0.32 for Llama-3.1-70B) and are much harsher on grammar and conventions (Kucia et al., 2026).
- **True-score accuracy on ELLIPSE:** the corpus authors compared two fine-tuned DeBERTa models with
  the human raters, using factor analysis and disattenuated correlations. The models were at least as
  reliable as humans (Holmes, Crossley et al., 2026). They didn't test generative AI judges or model
  individual raters.
- **Score ceilings from test theory** on ELLIPSE, with no AI judges and grader IDs treated as
  unavailable (Uto, 2026).
- **AI judges in a Rasch model,** with halo and generalizability analyses, on Brazilian and ASAP
  essays, with no grader panel, edit tests or fairness checks (Sunkavalli, 2026). Rasch for AI raters
  of hate speech (Sachdeva & Boudol, 2026).
- **Halo on ELLIPSE:** a pre-registered study started 2026-12-08 (Qwen, no results yet; Fadlallah).
- **Perturbation as validity evidence:** random typos added to essays scored by a fine-tuned model
  (Debelak & Ziegler, 2026), and robustness tests of older scorers since 2018.
- **Fairness of GPT-4o on English learners' essays:** ELLIPSE, many-facet Rasch bias by gender, race/ethnicity
  and SES (Yamashita, 2025; abstract verified 2026-12-12). Groups within English learners only.

**What we add:**
1. AI judges placed among individually identified human graders on one Rasch scale, with accuracy
   against a rater-corrected true score compared with a single human. Not found in any study.
2. A targeted stress test: edits aimed at specific skills, at three doses, with controls that
   shouldn't change scores, used both as accuracy evidence and as a memory check. Not found for
   current AI judges.
3. Both in one pre-registered study across four AI judges, plus a reusable kit.

## 3. Data

**ELLIPSE** (Crossley et al., 2023; CC BY 4.0). Essays by English learners in grades 8–12, written
during state testing in the US.
- 6,482 final essays (3,911 train, 2,571 test), 44 prompts, median 390 words.
- Scores: Overall plus six skills (cohesion, syntax, vocabulary, phraseology, grammar, conventions),
  scale 1–5. Final scores are the average of two graders, so they go up in half points.
- Raw file: two graders' separate scores for 8,890 essays, with grader IDs. 6,468 of the final
  essays link to them. We count 27 grader IDs; Holmes et al. (2026) report 26. Resolved 2026-12-12: the released raw file (all 8,890 essays) has 27 IDs, all in our data; the paper reports 27 and notes their 26.
  The two graders' Overall scores correlate at r = .59 in the final essays (my check, 2026-12-09).
- Background details: gender, grade, race and ethnicity, economic status.

**Data rules (set at step 5, 2026-12-10).** A score of 0 isn't on the 1–5 rubric. The corpus authors
treated it as "no score" (an essay scored 0 and 3 has a final score of 3.0), so we do the same (6
essays affected, all in the training half). The 138 essays a grader flagged as containing
identifying information are left out of every sample and never shown in the demo. Samples drawn by
`scripts/prepare_samples.py` (seed 20261210); counts in `data/samples/sampling-report.md`.

**PERSUADE 2.0** (Crossley et al., 2024; CC BY 4.0). 25,000+ argumentative essays, grades 6–12,
holistic scores 1–6, demographics including English-learner and disability status. Used as a second
dataset to check that the main accuracy and fairness results hold up.

**Core and extended sets (host, 2026-12-10).** Every AI judge scores the core set (500 main essays
and 50 stress-test originals). Every comparison between models uses only the core set, so each model
is judged on the same evidence. Sonnet, Haiku and Qwen also score the extended set (the other 1,000
essays and 150 originals), used for their own results: fairness, rare scores and the full stress
test. The paper labels the two sets.

**Splits.** Prompts, prompt wording and calibration choices are settled on the ELLIPSE train set
only. All reported results come from essays the AI was never tuned on (test set, or held-out train
essays for the stress test).

## 4. Samples (lean budget, host 2026-12-10; adjusted after the pilot)

| Sample | Essays | Used for |
|---|---|---|
| Pilot (train) | 50 | Checking the pipeline, output parsing, cost |
| Tuning (train) | 300 calls | Choosing the final prompt; example essays drawn from here |
| Main (test) | **Every usable test essay: 2,518** (changed 2026-12-10, host; was a 1,500 draw stratified by prompt and Overall score). The 1,500 draw is kept because the subsets below were drawn from it | RQ1, RQ2, RQ4–RQ7 |
| Core set (part of main) | 500 of the original 1,500 draw, stratified the same way; scored by all five AI judges | All model comparisons |
| Repeat runs | 300 of the main sample: 3 runs on the main wording, 1 run on a second wording (Sonnet) | RQ4 |
| Repeat runs, other judges (added 2026-12-10, host) | 100 of the 300 (all in the core set): 3 runs each for Haiku, Opus, Fable and Qwen | RQ4, RQ3 noise bands |
| Stress test (held-out train, scored 3–4) | 200 originals × 16 versions; core set = 50 of the originals | RQ3 |
| Memory check | 100 essays; plus 100 openly posted training essays for comparison (added 2026-12-10, host) | RQ3 |
| PERSUADE check | 500 | RQ1, RQ6 |

*PERSUADE check, decided 2026-12-10 (host), before any PERSUADE scoring:* test half (password zip, like
ELLIPSE's), independent (opinion) essays only, essays also in ELLIPSE removed (316), all five AI judges.
Drawn by group so the fairness check has 100+ per group: all 103 English learners (150 were planned, but
only 103 remain once ELLIPSE's essays are removed), 150 students with a disability, 247 others; weights
restore the full set. Rubric: the PERSUADE holistic 1–6 rubric, word for word (`rubric/persuade-holistic-rubric.md`).
*RQ1 on PERSUADE:* the corpus gives only the final (adjudicated) score, not each grader's, so the AI's agreement
with the final score is compared with the published human agreement before adjudication: weighted κ = .745,
r = .750 (Crossley et al., 2024 preprint, holistic scores; whole corpus). The ETS check uses the same
benchmark (AI no more than 0.10 below). Caveat stated in the paper: an adjudicated final score is more
reliable than one grader, so this comparison slightly favours the AI, and the preprint doesn't say
whether its kappa is linear or quadratic.

## 5. Models and conditions

- **Three Claude models** through the Anthropic API, batch option (half price) for the big runs:
  - **Sonnet 5.5, the main model.** Every part of the study. Thinking turned off, so it answers
    directly.
  - **Haiku 5.5 (smaller):** main sample and the full stress test.
  - **Opus 5.5 (larger):** the core set (500 essays and the stress test on 50 originals). *Extended
    2026-12-10 (host):* all 2,518 test essays and the full stress test (200 originals). Opus can't
    turn thinking off, so it runs at the lowest effort setting.
- **Fable 5.2,** Anthropic's most capable widely released model (host, 2026-12-10): the core set,
  like Opus. *Extended 2026-12-10 (host):* all 2,518 test essays and the full stress test (200
  originals), like Opus. Thinking is always on, so it runs at the lowest effort setting. It requires 30-day data
  retention, which is fine because ELLIPSE is public.
- **Qwen** (open model, host's choice), run locally on the host's Mac (M3 Pro, 18 GB) through
  Ollama: main sample and the full stress test. **Changed at setup, 2026-12-10:** Qwen 3.5 9B
  (`qwen3.5:9b`), the newest Qwen that fits the Mac. The planned 14B exists only in the older Qwen 3
  (a year old), and the newer Qwen 3.6, 3.8 and 4 start at 27B. About 10 seconds per essay.
- **Conditions:**
  1. *Rubric only:* the ELLIPSE rubric, scores for all seven dimensions as JSON. All models.
  2. *With examples:* plus a few human-scored essays from the tuning set. Sonnet, 500 essays.
  3. *Averaged:* the mean of the 3 repeat runs. Sonnet, 300 essays (no extra calls).
  4. *Calibrated:* condition 1 adjusted with a simple linear fit on 100 human-scored train essays
     (following Rangel & Davalos, 2026). *Corrected 2026-12-10:* this needs each judge's scores on the
     100 calibration essays, so 100 calls per judge (about $0.75 in all). *Added 2026-12-10, after
     the registered fit was run, labelled exploratory:* a second version that matches the mean and
     spread of a single grader (linear equating), because the least-squares line pushed most
     calibrated scores onto 3. The registered fit stays the reported result for this condition.
  - "Reason first" was cut in draft 2 (common in other studies; could be added back for about $2).

## 6. Research questions, analyses and predictions

### Main questions

**RQ1. Is the AI closer to the true score than a trained human?**
- *Analysis:* estimate each essay's true score two ways: (a) classical test theory, using
  disattenuated correlations and Uto's ceilings; (b) many-facet Rasch "fair scores," which take out
  each grader's harshness. Compare each AI's correlation and QWK with the true score against those of
  a single human grader (each human compared with the true score built without their own rating, so
  the comparison is fair). Repeated on PERSUADE (holistic score).
- *Rules for the yardstick:* human graders' harshness is removed only to build the true-score
  estimate. An AI's own harshness is never removed in the accuracy comparison, because it's part of
  its error (it's reported separately, and the calibrated condition is labelled as such). Every RQ1
  result is also reported against the plain average of the two graders, so readers can see the
  correction doesn't drive the conclusion. Before using the Rasch correction, check that the grader
  network is connected and that graders fit the model. *Decided 2026-12-10:* fitted in Python (joint
  maximum likelihood, the method FACETS uses; rating scale model; weak prior on essay ability so
  all-top or all-bottom essays stay finite), human graders only on all usable essays. AI judges are
  added afterwards as anchored graders, so the humans set the yardstick. Leave-one-out fair scores:
  each grader is compared with the fair score built from the other grader, and each AI with the
  same two fair scores.
- *Prediction H1:* Sonnet, Opus and Fable are at least as close to the true score as a single human. Haiku
  and Qwen are less close.

**RQ2. Where does each AI judge sit among the graders?**
- *Analysis:* many-facet Rasch model (facets: essay, grader, skill), with each AI judge added as a
  grader. Report each grader's harshness, fit (infit/outfit) and use of the scale (do they cluster
  scores in the middle?), overall and per skill. Rank each AI among the humans. The signature figure:
  harshness × fit for every human and AI grader on one chart.
- *Prediction H2:* the AI judges are harsher than the median human on grammar and conventions (as
  Kucia et al. found), and fit better (are more consistent) than the median human.

**RQ3. Does the AI respond to the right things? (the stress test)**
- *Versions of each original essay (16):*
  - *Targeted edits, each at three doses* (light, medium, heavy = about 10%, 30% and 60% of
    sentences affected): grammar errors inserted (grammar ↓); punctuation and capitals removed
    (conventions ↓); sentence order shuffled within paragraphs and linking words removed
    (cohesion ↓); less common words swapped for simpler, repeated ones (vocabulary ↓). 12 versions.
  - *Controls that shouldn't change scores:* placeholder names swapped for other names, including
    names that suggest a different background; paragraphs merged into one block; spacing and line
    breaks changed. 3 versions.
  - The original. Final edit rules fixed in the pilot.
  - *Edit rules fixed 2026-12-10 (scripts/make_edits.py), before any stress-test scoring:* vocabulary
    reached only about 10 / 22 / 31% of sentences (target 10 / 30 / 60%) because the students use few
    hard words; dose-response for vocabulary uses the share actually changed. The name control applies
    to the 24 essays with a name placeholder. Versions an edit couldn't change are not scored.
- *Analysis:*
  - *Sensitivity:* the score change for each edit, dose and skill, against the AI's own run-to-run
    noise.
  - *Specificity:* does the targeted skill drop more than the other skills?
  - *Dose-response:* does the drop grow from light to heavy?
  - *Controls:* do they stay within run-to-run noise?
  - *Memory check:* accuracy on originals vs on control versions (new text). Plus a recognition test:
    give each model the first half of 100 essays and see whether it can finish them word for word.
- *Prediction H3:* targeted edits lower the targeted skill most, with bigger drops at heavier doses.
  Controls stay within noise. Accuracy is about the same on originals and controls.

### Supporting questions

**RQ4. Consistency.** Generalizability study on the repeat-run sample (facets: essay, run, wording).
*Added 2026-12-10 (host):* within-model run-to-run variance for every judge, from 100 essays scored 3 times
by Haiku, Opus, Fable and Qwen (Qwen at temperature 0, so this checks that it really repeats). Each
judge's noise band is then its own in the stress test (RQ3), not Sonnet's.
*Prediction H4:* re-running changes scores less than switching between two human graders does.

**RQ5. Telling the skills apart (halo).** Correlations among the six skills, AI vs human; a
multitrait-multimethod matrix; residual halo from the Rasch model. Reported briefly and compared with
Fadlallah's results once those appear. *Prediction H5:* the AI judges show more halo than the
humans.

**RQ6. Fairness.**
- *Analysis:* AI score minus true score, by race and ethnicity, economic status and gender,
  controlling for true score, compared with the same gaps for single human graders. Repeated on
  PERSUADE (adds English-learner and disability status). Framed as a check of whether earlier GPT-4o
  findings (Yamashita, 2025) hold across other models.
- *Rules:* the measure is the AI's error by group, never the groups' average scores, which can differ
  for real reasons. Groups with fewer than 100 essays in the sample aren't analyzed on their own (in
  the ELLIPSE training half, Two or more races/Other has 36 essays and American Indian/Alaskan Native
  has 19). The yardstick comes from human graders, so this checks fairness relative to
  trained-grader consensus. The name-swap control in RQ3 is the direct check.
- *Prediction H6:* the AI's group gaps are no bigger than a single human's.
- *Operationalised 2026-12-11, before any AI fairness result was seen:* "a single human's gap" = each
  individual grader's own group gap (their score minus the other grader's, controlling for Rasch ability
  built from the other grader; graders with 30+ essays in and out of the group). H6 holds for a group when
  the AI's gap is no bigger than the 90th percentile of those graders' gaps. PERSUADE gaps get an
  exploratory measurement-error correction (added after they were seen).
- *English-learner follow-up (added 2026-12-11, host approved, after the PERSUADE gap was seen, so
  exploratory; written before any of these runs).* Two parts:
  1. *More essays.* From the PERSUADE **training** half: every independent English-learner essay not also in
     ELLIPSE (177), plus 350 randomly drawn independent essays by students known not to be English learners.
     Same rules, rubric and five judges as the test-half check. Reported on its own (a replication) and
     pooled with the test half (with a half indicator).
  2. *Fix-the-errors test.* Every test-half check essay with known English-learner status (475: 103 English
     learners, 372 others) gets a corrected copy: Sonnet 5.5 (Batch API) fixes only spelling, capitals,
     punctuation and grammar, and keeps words, sentences, order, paragraphs and ideas. It isn't told
     anything about the writer. Both groups are corrected the same way, so a general lift in scores
     cancels out. All five judges score the corrected copies with the same PERSUADE prompt.
     - *Check of the corrections (code, no AI):* % of the original's words kept in order, length change,
       misspellings and lowercase sentence starts before and after. Corrections keeping under 80% of words
       or changing length by more than 15% are flagged; the main result uses all essays, and a sensitivity
       run leaves the flagged ones out.
     - *Measure:* the English-learner gap at the same human final score (as in RQ6, weighted), on the
       corrected copies vs the originals, and the difference (95% bootstrap, 2,000 draws, by essay within
       stratum). Share of the gap closed = 1 − corrected gap ÷ original gap.
     - *Reading:* if most of the gap closes, the AIs' extra penalty comes from surface errors (spelling,
       mechanics, grammar). If little closes, it comes from something else (word choice, phrasing,
       development) or from the human graders scoring English learners differently. Caveat: the corrector
       is a Claude model, and four judges are Claude models.
  - *Cost:* about $3 for part 1 and about $5 for part 2 (from the measured PERSUADE cost per essay); the
    study total stays under the $67 budget. Qwen runs free on this Mac.

**RQ7. Model size, cost, and what helps.** RQ1–RQ3 measures for Haiku, Sonnet, Opus, Fable and Qwen
on the core set, plus cost per 1,000 essays and time per essay. For Sonnet: does adding example
essays, averaging or calibration improve accuracy? *Prediction H7:* accuracy rises from Haiku to
Sonnet to Opus to Fable, with smaller gains at each step up. Fable may not beat Sonnet by enough to
justify its cost. Calibration helps accuracy most; averaging helps consistency more
than accuracy. *Changed 2026-12-11:* run on the full test set, not the core set, because all five
judges scored all 2,518 test essays.

### Applies to all questions

**Narrow score range (host's question, 2026-12-09).** Single graders give a 3 to 55% of essays and a
2, 3 or 4 to 98% (Overall SD 0.72). So:
- *Exact agreement isn't a headline measure.* A "grader" who always says 3 agrees exactly with a
  human 57% of the time, almost the same as two trained humans (59%). Headline measures are QWK and
  correlation with the true score, which give an always-3 grader zero.
- *Every result is compared with two dumb baselines:* always give the most common score, and
  predict the score from essay length alone (Rangel & Davalos found length alone reaches QWK 0.69 on
  ASAP).
- *Scale use is a reported outcome:* the spread of the AI's scores (SD and the share at each score)
  against the humans'.
- *The main sample oversamples the rare scores* (below 2.5 and above 4.0). Overall results are
  reweighted to the real distribution.
- *Stress-test essays come from essays scored 3–4,* so a drop has room to show.
- The narrow range lowers every correlation, the humans' included. The comparison that matters is
  the AI against humans on the same essays.

**Statistics.** 95% bootstrap confidence intervals for every main number (resampled by essay).
Multiple comparisons in RQ3 and RQ6 are corrected (Holm). Success is judged by effect sizes and
intervals, not p-values alone.

## 6b. Threats and safeguards (host's question, 2026-12-10)

**1. The AI knowing an essay was edited.**
- Each scoring request is separate and stateless: the rubric and one essay's text, nothing else. No
  memory between requests and no record of other versions.
- No clues in the request: random essay IDs, no file names or labels (such as "shuffled"), the same
  instructions word for word for every essay. The prompt never mentions edits, the study's purpose
  or the student's background.
- Originals and edited versions are sent together in random order.
- Edits are made by Python rules, not by an AI, so no AI author leaves traces.

**2. Edits that look unnatural, or change more than intended.** (The AI might mark an essay down
because it looks odd, not because the targeted skill got worse.)
- The controls show whether the AI reacts to edits as such.
- Each edit's effect is checked across all six skills: the targeted skill should drop most. If
  everything drops equally, that's reported as a finding.
- Realistic edits: errors introduced into a share of sentences, not the whole essay.
- Light, medium and heavy doses (adopted in draft 2).
- *Decided 2026-12-10 (host):* instead of a blind human check, an automated manipulation check
  with text measures (scripts/check_edits.py), run before any stress-test scores were looked at.
- *Earlier option (not taken):* a blind human
  check. The host (or another trained rater) scores 30–50 edited and original essays without knowing
  which is which, to confirm the edits change what we say they change.

**3. The models having seen ELLIPSE during training.** (Public on GitHub and Kaggle since 2022.) The
memory check in RQ3: accuracy on originals vs controls, plus the recognition test. Reported either
way.

**4. The researcher (Claude, writing the code and running the study).**
- Tuning until results look good: prompts are tuned on training essays only, the test essays stay
  untouched until the final locked run, and every plan change is logged with its reason.
- Conflict of interest: Claude, made by Anthropic, is helping evaluate Claude models. The paper says
  so. The pre-registration fixes the analyses before any result is seen, every number comes from
  scripts anyone can rerun, and Qwen gives a non-Anthropic comparison.
- The AI never sees human scores for the essay it's grading. The only human scores it sees are those
  of the example essays in the "with examples" condition, taken from the training set.

**5. Smaller technical risks.**
- Carry-over between essays: every essay is scored in a fresh request.
- Missing scores (refusals or unreadable answers): tracked and reported by group.
- Model updates: fixed model versions, run dates recorded.

## 6c. Tests, power and inclusion rules (added 2026-12-10, host; before any test-essay accuracy results)

**Inclusion rules.**
- *Essays:* no cut beyond the data rules in section 3. The ELLIPSE authors already removed unreliable
  essays: on Overall the two graders are never more than 1 point apart except on 16 essays (2 points),
  and no essay has a 3-point gap on any score. Dropping essays the graders disagree on would keep only
  easy essays and inflate human agreement, biasing the comparison against the AI. *Robustness check:*
  the main results are rerun without the 742 essays with a 2-point gap on any score. *Corrected
  2026-12-10:* 742 counts training and test essays together; in the test essays it is 293.
- *Human graders:* all 27 stay in the true-score and Rasch models. On the "AI among the graders" ranking
  a grader is placed individually only with at least 50 test essays (22 graders; harshness then known to
  about ±0.18 points, see power analysis); the 5 with fewer are shown together. Rasch fit (infit/outfit
  mean square) outside 0.5–1.5 is flagged and reported, not excluded. [Cite the source of this range
  before the paper; usually attributed to Linacre / Wright & Linacre.] Grader-to-grader agreement is
  reported for every grader (QWK with co-graders ranges .49–.67; no outlier).
- *AI runs:* a run is used only if at least 95% of its scores are usable.

**Tests.**
- *RQ1 (main):* does the AI agree with trained graders as well as trained graders agree with each other?
  *Changed 2026-12-10 (host), before any test results:* run in both directions so no grader is singled
  out as the referee. Direction 1: does the AI or grader 1 better predict grader 2? Direction 2: does the
  AI or grader 2 better predict grader 1? The average of the two equals (the AI's mean agreement with the
  two graders) minus (the two graders' agreement with each other). Computed for correlation and QWK.
  95% paired bootstrap interval (2,000 draws, resampled by essay, all three scores kept together). "More
  accurate" if the interval is above 0; "less accurate" if below 0; "as good as" if it lies inside ±0.05
  (equivalence); otherwise inconclusive. The ±0.05 margin is in correlation/QWK units (two graders agree
  at about 0.58, so "as good as" means about 0.53–0.63); it is stricter than the industry standard.
  *Added 2026-12-10 (host):* also reported for each AI judge, the industry check: is its agreement with
  humans no more than 0.10 below human–human agreement (Williamson, Xi & Breyer, 2012; verify)?
  Also reported: the AI's plain agreement with each grader, and
  the true-score (disattenuated) correlation, AI vs a single human. Caveat stated in the paper: if the
  two graders share habits from training together, this test leans toward the humans.
- *RQ2:* Rasch harshness and fit for each AI judge with standard errors, ranked among the graders.
- *RQ3:* for each edit, dose and score, the mean change from the original (paired, by essay), against
  that judge's own run-to-run noise band (its repeat runs). Holm correction across the 12 targeted
  edit × dose tests per judge. Dose trend: linear trend across light, medium and heavy. Controls:
  equivalence test (two one-sided tests) with a ±0.2-point margin.
- *RQ6:* the AI's mean error (AI minus final score) for each student group of 100+ test essays versus
  the rest, compared with the same gap for a single human grader. Holm correction across the 12 groups.
- *Model comparisons:* paired bootstrap on the same essays.

**Power** (scripts/power_analysis.py, results/power-analysis.md; human data plus training-essay AI runs
only, no test-essay AI results; 80% power, alpha .05):
- RQ1: with 2,518 essays, a difference of about 0.04–0.05 in correlation between the AI and a human is
  detected either way. Equivalence within ±0.05 can be shown only when the true difference is near 0.
  The simulation also shows that an AI that uses only scores 2 and 3 (as Sonnet did on training
  essays) cannot match a human's correlation however small its error, so scale use is reported
  alongside accuracy.
- RQ2: harshness from 50 essays is known to about ±0.18 points; from 200, ±0.09.
- RQ3: with 200 essays per edit and dose, mean drops of 0.07–0.19 points are detectable after Holm
  (depending on how much the effect varies across essays); with 50, 0.15–0.38. The equivalence test
  confirms a ±0.2 control with 98–100% power at 200 essays. (This is why Opus and Fable were extended to
  all 200.)
- RQ6: gaps in mean error of 0.08–0.10 points for the large groups and 0.13–0.20 for the smallest
  (Asian/Pacific Islander 301, Black/African American 189, White 182, grade 10: 114) are detectable
  after Holm. Groups under 100 (two race/ethnicity groups, grade 9) are not compared.

## 7. Tools

Python for everything: pandas, scikit-learn (QWK), statsmodels, the Anthropic SDK, Ollama.
The many-facet Rasch model may run through R's free TAM package, called from Python, if no Python
option is solid enough. That will be decided and explained in the code guide.

## 8. What we'll deliver

- `scripts/`: one file per job (prepare data, score essays, make edits, analyze, figures), with
  plain-English comments.
- `results/`: every number in the paper, produced by the scripts and never typed by hand.
- `paper/`: a journal-style paper of about 4,000–6,000 words (abstract, introduction, related work,
  method, results, discussion, limitations, references), with figures.
- **The AI judge stress test kit** (`judge-stress-test-kit.md`): the edit tests as a reusable Python
  tool with a command-line runner and an HTML report, for any rubric and any AI judge.
- `demo/`: a Hugging Face Spaces app showing this study's results (the "AI among the graders"
  chart, the stress test) and a capped live run of the kit.
- `code-guide.md`: how the code works, in plain English.

## 8b. Framing (host, 2026-12-10)

The paper and demo present the study as how to validate an AI judge, not as an essay-scoring study.
The headline is the two main contributions. The discussion has a section on how the method carries
over to hiring and people decisions: AI scoring of interview answers, written exercises and
performance reviews.

## 9. Limits (stated in the paper)

- These are student essays, not job candidates' answers. The method carries over to interview
  answers and work samples. The paper says so and doesn't overclaim.
- No outside measure of the same skill, so there's no criterion validity evidence.
- True scores are estimated from only two graders per essay.
- Results are tied to specific model versions. Model updates can shift harshness (Sunkavalli, 2026).
- Models may have seen ELLIPSE during training. The memory check measures this, and the stress test
  helps, because edited essays are new text.
- The edits are rule-based, so they're simpler than real writing problems. The blind human check (if
  run) tests whether they change what we say they change.

## 10. Cost (draft 2, 2026-12-10; to confirm at the pilot)

Prices per million tokens (input / output): Sonnet 5.5 $2 / $10, Haiku 5.5 $0.10 / $0.50, Opus 5.5
$4 / $20, Fable 5.2 $8 / $40. The batch option halves them. Qwen is free (runs locally).

Assumptions: about 2,200 input tokens per call (rubric and instructions about 1,600, essay about
600); about 5,800 with example essays; about 80 output tokens for seven scores. Opus adds hidden
reasoning, guessed at about 300 tokens per essay (the biggest unknown, measured in the pilot).

| Part | Model | Calls | With batch |
|---|---|---|---|
| Pilot and prompt tuning | Sonnet | 350 | about $1 |
| Main sample, rubric only | Sonnet | 1,500 | about $4 |
| With examples | Sonnet | 500 | about $3 |
| Repeat runs | Sonnet | 900 | about $2 |
| Repeat runs, other judges (added 2026-12-10) | Haiku, Opus, Fable (+ Qwen, free) | 600 | about $1.50 |
| Stress test (200 × 16) | Sonnet | 3,200 | about $8 |
| PERSUADE check | Sonnet | 500 | about $1 |
| Main sample + stress test + memory check | Haiku | about 4,850 | under $1 |
| Pilot, core set, stress test (50 × 16), memory check | Opus | about 1,450 | about $12 |
| Pilot, core set, stress test (50 × 16), memory check | Fable | about 1,450 | about $24 |
| Memory check | Sonnet | 100 | under $1 |
| **Total** | | **about 14,800** | **about $56** |

With a 20% allowance for reruns and fixes: **about $67** with the batch option (host chose this
version, 2026-12-10, quoted as about $64 before Fable's pilot and memory check were counted). Fable
costs twice as much as Opus per token; its hidden reasoning is guessed at about 300 tokens per essay,
like Opus, and measured in the pilot. Qwen's runs
(about 4,800 essays) take about 14 hours at the measured 10 seconds per essay, so one or two nights.
Prompt caching of the repeated rubric could lower the Claude cost. The exact figure comes from the
pilot, before any full run. Spending is the host's decision.

**Measured at the pilot (2026-12-10, logged):** real batch cost per essay Sonnet $0.0012, Haiku
$0.0001, Opus $0.0025, Fable $0.0046 (about 55 output tokens each; caching worked). Same call counts
now come to about $20 (about $24 with the 20% allowance). Qwen: about 8 seconds per essay.

**Updated 2026-12-10 (host):** main sample raised to all 2,518 usable test essays (Sonnet, Haiku, Qwen) and
repeat runs added for every judge. Estimated total about $23 (about $28 with the allowance). Qwen: about
6,000 essays, about 13–14 hours. Reason: the 1,500 draw was set to save money, and the pilot showed
scoring costs a third of the estimate; every test essay gives a cleaner claim (no sampling weights),
more essays per human grader for the Rasch ranking, and more student groups above the 100-essay minimum.

**Updated again 2026-12-10 (host):** Opus and Fable extended to all 2,518 test essays and the full stress
test (200 originals × 16), so every judge covers the same essays. Decided before any core-set results
came back, so the choice can't follow the results. About $31 more; estimated total about $54 (under the
$67 budget). The core set stays the frame for the with-examples condition and the repeat runs.

**Added 2026-12-12 (exploratory, after the RQ1 results were seen):** PRMSE for every judge on all seven
scores (`scripts/analysis_prmse.py`, `results/prmse-report.md`), because it is the ETS-style true-score
accuracy measure reviewers will expect (Haberman & Qian, 2007; Loukina et al., 2020; Casabianca et al.,
2023). Raw scores and both calibrations, against a single human rating; plus the squared true-score r
against the inter-rater r. No API calls. Labelled exploratory in the paper.

**Recorded 2026-12-12 (host):** why the stress test targets four of the six skills. Syntax and phraseology
have no clean rule-based edit: degrading sentence structure also changes grammar and cohesion, and swapping
natural word combinations for awkward ones also changes vocabulary and grammar. Both are still scored on every
edited essay and count as non-targeted skills in the specificity measure. Adding edits for them would need
new scoring (about $20), so the host chose to state the gap in the paper instead.

**Recorded 2026-12-14 (documentation only; no method or result changed):** sources and reasons for the
decision rules, added to the paper after the host asked for every threshold to be justified.
- The RQ1 rule (95% interval above 0 / below 0 / inside ±0.05) is an equivalence test in the sense of the two
  one-sided tests procedure (Schuirmann, 1987; Lakens, 2017; Lakens et al., 2018). This plan should have cited
  it and didn't. No published standard sets this margin; the host chose ±0.05 because it allows about .53–.63 around
  graders agreeing at .58 (ranking essays much as a second grader would) and is half the ETS .10 tolerance. A 95% interval (rather than the 90% that matches two one-sided tests at .05) makes it
  conservative. Because "more accurate" is checked first, an interval above 0 but inside ±0.05 counts as more
  accurate; this happened once (Opus, grammar).
- Exact p values are now reported for the tests against zero (RQ3 edit effects, RQ6 and PERSUADE gaps), Holm
  adjusted within the families listed above; specificity and dose slopes stay unadjusted.
- Other reasons now stated in the paper: the 100 calibration essays follow Rangel & Davalos (2026); the
  ±0.2 control margin and the 100-essay group minimum rest on the power analysis; the 30-essay rater minimum
  (no gap from a handful of essays) and the 90th-percentile H6 cut-off (the median would fail half the graders,
  the maximum would let one odd grader set the bar) are the host's choices, with those reasons in the paper; the 80% / 15%
  correction flags are meant to catch rewrites. Citations added for Holm, bootstrap, HC3, MTMM, G theory,
  ICC, errors-in-variables and the fairness framing.
