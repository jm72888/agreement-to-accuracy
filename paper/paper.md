# From Agreement to Accuracy: Evaluating Five Large Language Models Against Trained Essay Raters

**Jason Marks**  
Independent researcher  
Contact: jm72888@gmail.com

*Preprint, 2026-12-15. Not peer reviewed.*

*Author note.* Jason Marks holds a PhD in industrial and organizational psychology from Louisiana Tech University. ORCID: 0009-0003-4839-1020.

---

## Abstract

Evaluations of large language models (LLMs) as essay raters usually report agreement with human scores. Because trained raters disagree, agreement cannot distinguish a rater closer to the true score from one that reproduces human error. I tested whether LLM raters are as accurate as a trained human rater. On 2,518 ELLIPSE essays by English learners, each scored by two of 27 identified raters, I compared five LLMs: Claude Haiku 5.5, Sonnet 5.5, Opus 5.5 and Fable 5.2, and the open-weight Qwen 3.5 9B. On the Overall score, Opus and Fable matched human–human rank-order agreement (r = .581; gaps +.003 and +.021, within a ±.05 equivalence margin), and against many-facet Rasch fair scores Fable was more accurate than a single rater (r gap +.042, 95% CI [.024, .060]). Every model fell short on score-level agreement, chiefly because all were more severe than the average rater (by 0.39–0.87 points on the 1–5 scale); a linear calibration on 100 essays removed most of this shortfall for Sonnet and Opus but widened it for the other three. All five lowered grammar, conventions and cohesion scores as targeted edits grew heavier, largely ignored irrelevant edits and changed far fewer scores on rescoring than switching raters did. On ELLIPSE, no model's subgroup error gaps exceeded individual raters'. On 500 PERSUADE 2.0 essays, however, every model scored English learners 0.18 to 0.45 points (1–6 scale) lower than other students with the same human score; correcting surface errors closed at most a third of this gap.

**Keywords:** automated essay scoring, large language models, rater accuracy, many-facet Rasch measurement, fairness, English learners

---

## 1. Introduction

Large language models (LLMs) can now score essays without task-specific training: given a rubric and an essay, the model returns a score. Schools, testing organizations and employers have begun to use them this way, and the evidence usually offered for their use is agreement with human scores, most often quadratic weighted kappa (QWK) or a correlation.

Agreement is a weak criterion because human ratings are not the true score. In ELLIPSE, the corpus analyzed here, two trained raters scoring the same essay correlate at only about .58 on the Overall score. An automated rater that correlates .58 with one of them may be as accurate as a trained human rater, or it may capture different, equally valid information along with different error. Agreement alone cannot distinguish these cases, and it imposes a ceiling: when human ratings are this unreliable, no scorer can correlate with a single rater much above .76, the square root of .58 (Uto, 2026).

The question that matters for deciding whether to use an LLM rater is therefore one of accuracy: is the model at least as close to an essay's true score as a trained human rater? If it is, substituting the model for the second human rater costs nothing in accuracy. If it is not, the shortfall and its distribution across students need to be known.

This paper addresses that question for five current LLMs using ELLIPSE, a public corpus of English learners' essays in which each essay carries two independent ratings on seven scales and every rater is identified. Rater identifiers support two analyses. The first is a like-for-like benchmark: each model's agreement with each rater is compared with the agreement between the two raters. The second is a true-score estimate: a many-facet Rasch model places every rater, human or model, on a common severity scale and yields fair scores adjusted for each rater's severity.

Average accuracy is a necessary but not sufficient condition for use. A rater can be accurate for construct-irrelevant reasons, such as rewarding length, or accurate overall but less accurate for particular groups of students. The study therefore also examines whether each model responds to the intended features of writing (a perturbation test with controlled edits), whether its scores are consistent, whether it distinguishes the analytic traits, and whether its errors differ by group. A second corpus, PERSUADE 2.0, provides a check on the main findings and adds a comparison that ELLIPSE cannot support: English learners versus other students.

Seven research questions guided the study:

- **RQ1. Accuracy.** Is each LLM as close to the true score as a trained human rater?
- **RQ2. Severity and fit.** How severe and how consistent is each LLM relative to the individual human raters?
- **RQ3. Construct sensitivity.** Do targeted edits lower the targeted trait score, more at heavier doses, while construct-irrelevant edits leave scores unchanged?
- **RQ4. Consistency.** Does rescoring with the same model change scores less than switching human raters?
- **RQ5. Halo.** Does each LLM differentiate the six analytic traits as well as the human raters do?
- **RQ6. Fairness.** Are each LLM's errors larger for some groups of students than those of a single human rater?
- **RQ7. Model size, cost and scoring conditions.** How do accuracy and cost change with model size, and do example essays, averaging or calibration improve accuracy?

The study makes four contributions. It recasts the established comparison with human–human agreement as an explicit test of relative accuracy, with interval estimates and an equivalence rule, and complements it with true-score estimates from disattenuated correlations, the proportional reduction in mean squared error (PRMSE) and a Rasch model, all applied to the same essays. It positions LLM raters among 27 identified human raters. It introduces a dose-controlled perturbation test with construct-irrelevant controls. Finally, it documents a large and replicable English-learner gap on PERSUADE that the primary corpus could not have revealed.

## 2. Related work

**LLMs as essay raters.** Zero-shot LLM scoring, in which the model receives the rubric but no human-scored example essays, has been evaluated on the major public corpora. On ELLIPSE, Kucia et al. (2026) report at most moderate agreement for open models (best Overall QWK 0.321) and a strong tendency to under-score grammar and conventions. Rangel and Davalos (2026) find that zero-shot open models compress scores toward the middle of the scale (best QWK 0.604); with 100 human-scored essays, calibrating a single model helps little, whereas combining the strongest models with essay length reaches a QWK of 0.758. Sunkavalli (2026) audits a dozen LLM raters with Rasch and generalizability methods on other corpora and reports large differences in severity, including shifts between versions of the same model. Across these studies, LLM scores depart from human scores in level and spread, through severity or compression toward the middle of the scale, as well as in rank order. All of them, however, measure agreement with the final human score; none compares a model with a second, identified human rater.

**Ceilings and true scores.** Uto (2026) derives the maximum attainable QWK from the reliability of the human scores and shows that, on ELLIPSE, mean human–human QWK across the six analytic traits (0.501) is well below that maximum (0.816). Holmes et al. (2026), the corpus authors, use confirmatory factor analysis and true-score (disattenuated) correlations to show that encoder models (DeBERTa) fine-tuned on ELLIPSE, that is, trained further on the corpus's human-scored essays, are at least as reliable as human raters. I adopt the same view of human scores as fallible measurements, apply it to generative LLMs used without fine-tuning, and add a rater-level Rasch analysis.

**Standards for automated scoring.** Testing programs evaluate automated scores against human–human agreement. The widely used Educational Testing Service (ETS) guidelines (Williamson et al., 2012; as applied in Ramineni et al., 2015) require automated–human QWK and correlation of at least .70, no more than .10 below human–human agreement, with standardized mean differences no larger than .15 overall and .10 for subgroups. The degradation criterion already uses human–human agreement as its baseline; the human–human benchmark used here formalizes that comparison as an estimate of relative accuracy, with intervals and an equivalence rule. ETS researchers have also proposed PRMSE, which evaluates automated scores against the human true score directly (Haberman & Qian, 2007; Loukina et al., 2020; Casabianca et al., 2023). I report the .10 degradation criterion and PRMSE alongside the tests developed here.

**Perturbation tests.** Earlier neural essay scorers failed to penalize grammatical but incoherent sequences of sentences (Farag et al., 2018) and, on average, gave higher rather than lower scores when unrelated content was added (Kabra et al., 2021). Debelak and Ziegler (2026) propose testing standards for AI-based scores that include robustness checks with small input changes, such as inserted typos, and note that such checks also bear on construct validity. The perturbation test used here targets one trait at a time, varies the dose and includes edits that should leave scores unchanged.

**Fairness.** Yamashita (2025) fitted a many-facet Rasch model to ELLIPSE with GPT-4o as an additional rater and found no substantial bias by gender or economic status but significant bias by race and ethnicity: Asian/Pacific Islander writers were scored higher, and Hispanic/Latino writers lower, than expected. Because every ELLIPSE writer is an English learner, that design cannot compare English learners with other students. On PERSUADE, Tate et al. (2024) found lower AI–human agreement for English learners than for other students. I test subgroup differences in error, conditional on estimated writing ability, against the corresponding differences for individual human raters.

## 3. Method

### 3.1 Data

**ELLIPSE.** The English Language Learner Insight, Proficiency and Skills Evaluation corpus (Crossley et al., 2023) contains argumentative essays written by English learners in grades 8 to 12 in response to 44 prompts. Two trained raters scored each essay on an Overall score and six analytic traits (cohesion, syntax, vocabulary, phraseology, grammar and conventions), each on a 1–5 scale. The corpus authors report pre-adjudication Cohen's kappa of .599 for Overall and .518 to .593 for the analytic traits; essays whose two ratings differed by more than one point were adjudicated, that is, given a final score after further review. The released rating file contains each rater's separate scores and a rater identifier for 8,890 essays. I counted 27 rater identifiers; the corpus paper reports 26 raters.

I used the corpus authors' train–test split. I fixed two data rules before scoring. A score of 0 is not on the rubric; following the corpus authors, I treated it as missing (6 training essays). The 138 essays that a rater flagged as containing identifying information were excluded from all samples. This left 6,330 usable essays: 2,518 test and 3,812 training. All ELLIPSE results are based on the test essays, except the perturbation test, which uses held-out training essays not used for prompt development.

**PERSUADE 2.0.** PERSUADE 2.0 (Crossley et al., 2024) contains more than 25,000 argumentative essays by students in grades 6 to 12, scored holistically on a 1–6 scale, with demographic variables including English-learner and disability status. Only the final, adjudicated score is released. After removing 316 essays that also appear in ELLIPSE, I drew 500 independent essays (written without assigned source texts) from the corpus's test half. To ensure at least 100 essays per focal group, I included all 103 English learners, 150 students with a disability and 247 other students, and weighted all estimates back to the population of eligible essays.

### 3.2 Models

Five models scored every essay (Table 1). I accessed the four Claude models through the Anthropic Batch API (a service that processes large sets of requests asynchronously at a reduced price) at the low effort setting, which limits how much text, including reasoning, a model generates per request. I chose the low setting to limit cost, because higher settings did not change Sonnet's accuracy in prompt development (Section 3.3). Extended thinking is reasoning that a model writes out before giving its answer. Haiku 5.5 ran with thinking disabled. Sonnet 5.5 ran with thinking permitted only between tool calls (requests from the model to external functions); a scoring request involves no tool calls, so Sonnet scored without thinking. Opus 5.5 and Fable 5.2 do not allow thinking to be disabled. Qwen 3.5 9B is an open-weight model: its parameters (learned weights) are publicly released, so it can be run on one's own computer, and "9B" denotes its approximately 9 billion parameters. It is the most recent Qwen model that fits in laptop memory, and it ran locally through Ollama, software for running open-weight models on a personal computer, on an Apple M3 Pro with 18 GB of memory. It ran at temperature 0, which makes the model choose the most probable output at each step, so that repeated requests return nearly identical scores.

**Table 1.** *LLM raters and settings*

| Model | Developer | Access | Settings |
|---|---|---|---|
| Haiku 5.5 | Anthropic | Batch API | Thinking disabled, low effort |
| Sonnet 5.5 | Anthropic | Batch API | No thinking before scoring, low effort |
| Opus 5.5 | Anthropic | Batch API | Thinking enabled, low effort |
| Fable 5.2 | Anthropic | Batch API | Thinking enabled, low effort |
| Qwen 3.5 9B | Alibaba (open weights) | Local, Ollama | Temperature 0 |

### 3.3 Scoring prompt

All models received the same system prompt, the standing instructions sent with every essay: a brief role statement; five scoring rules (assign whole-number scores from 1 to 5; judge English proficiency rather than the writer's opinion or persuasiveness; apply each dimension's own descriptors; use the full range where warranted; return only the scores); and the ELLIPSE rubric verbatim (Appendix A). Models returned seven scores in JSON, a structured text format that software can read directly. For PERSUADE, the prompt contained the PERSUADE holistic rubric verbatim and requested a single score from 1 to 6. I selected the prompt using 300 scoring requests on training essays. None of the wordings or effort settings I tested changed Sonnet's accuracy or severity, so I kept the simplest version, which is the easiest to reproduce.

Every model scored all 2,518 ELLIPSE test essays, the 200 perturbation-test originals and their edited versions, the 500 PERSUADE essays and the rescoring samples described in Section 3.5. In the main runs, every model returned usable scores for every essay.

### 3.4 Analysis plan

The analysis plan, specifying research questions, predictions, measures and decision rules, was written and fixed on 2026-12-10, before the main scoring runs. It was not publicly preregistered; it is published with the code, together with a dated log of every change. Analyses added after results were observed are labeled exploratory. A power analysis, run on the human ratings and on model scores for training essays before any test-essay results were analyzed, is also published with the code; it informed the sample sizes and minimum group sizes described below. Table 2 lists each prediction with its main measure and the essays it uses; Section 3.5 describes each measure.

**Table 2.** *Predictions, main measures and samples*

| Research question | Prediction | Main measure | Essays |
|---|---|---|---|
| RQ1. Accuracy | **H1.** Sonnet, Opus and Fable are at least as close to the true score as a single human rater; Haiku and Qwen are less close. | Model–human agreement minus human–human agreement (r and QWK) | 2,518 ELLIPSE test essays |
| RQ2. Severity and fit | **H2.** The LLMs are more severe than the median human rater on grammar and conventions and fit the Rasch model better than the median rater. | Rasch severity (points on the 1–5 scale) and infit | 6,330 ELLIPSE essays (human raters); the 2,518 test essays (models) |
| RQ3. Construct sensitivity | **H3.** Targeted edits lower the targeted trait score more than other scores, with larger effects at heavier doses; control edits produce changes within rescoring noise; and accuracy is similar on original and control versions. | Score change after each edit (edited minus original) | 200 held-out ELLIPSE training essays, 15 edited versions each |
| RQ4. Consistency | **H4.** Rescoring with the same model changes scores less than switching human raters. | Score change between two runs vs. between the two human raters | 300 ELLIPSE test essays (Sonnet); 100 of them (other models) |
| RQ5. Halo | **H5.** The LLMs show more halo than the human raters. | Correlation among a rater's six trait scores | 2,518 ELLIPSE test essays |
| RQ6. Fairness | **H6.** Each LLM's subgroup error gaps are no larger than those of a single human rater. | Group difference in rating error at the same ability | 2,518 ELLIPSE test essays; 500 PERSUADE essays (descriptive) |
| RQ7. Model size, cost and scoring conditions | **H7.** Accuracy increases from Haiku to Sonnet to Opus to Fable, with diminishing gains, and calibration improves accuracy more than the other conditions. | Correlation with the mean human score; cost per 1,000 essays | 2,518 ELLIPSE test essays; Sonnet conditions on 500 and 300 of them |

### 3.5 Measures

**True score and reference scores.** Accuracy is judged against each essay's true score. Following classical test theory, the true score is the essay's expected rating across the population of trained raters: the score a very large panel would converge on. It is never observed, so I estimate how closely each rater approaches it in three ways: (a) the human–human benchmark, which infers accuracy from the correlations among the two human ratings and the model's score, following the logic of the correction for attenuation (Spearman, 1904); (b) PRMSE, which estimates squared error relative to the true score from the same two ratings; and (c) many-facet Rasch fair scores, which remove each rater's severity. None of the three treats the mean of the two human ratings as the true score. That mean has a reliability of about .74 (two raters correlating .581; Spearman–Brown formula) and serves only as a working reference in secondary analyses: the calibration target, the error term in the fairness models, the memorization check and the model-size comparisons in RQ7.

**Inference.** Comparisons with the human benchmark are reported as differences with 95% bootstrap intervals and judged with the equivalence rule described below, because the question is whether a model is as accurate as a human rater, which a test against zero cannot establish. Tests of whether an effect differs from zero (the perturbation effects in RQ3 and the subgroup gaps in RQ6) are reported with exact *p* values. Where such tests form a family, *p* values are adjusted with Holm's (1979) sequential procedure (*p*<sub>Holm</sub>), which controls the probability of at least one false positive across the family: across the 12 targeted tests per model in RQ3 and across the groups for each model in RQ6. I report the RQ3 specificity and dose–response tests unadjusted, because they describe effects already established by the Holm-adjusted tests.

**Human–human benchmark (RQ1).** The main RQ1 test asks whether a model agrees with the human raters as well as they agree with each other. Every essay has two human ratings. For each model and each of the seven scores, the gap is

> gap = (model's agreement with rater 1 + model's agreement with rater 2) / 2 − agreement between rater 1 and rater 2.

A gap of zero means that the model can stand in for either rater as well as the other rater can; a positive gap means it does so better. The reasoning follows the correction for attenuation. If the model's errors are independent of the raters' errors, the correlation between any two of the three scores equals the product of their correlations with the true score. A model that correlates with each rater as strongly as the raters correlate with each other therefore tracks the true score as closely as a single rater does.

Agreement was measured in two ways: Pearson's r for rank-order agreement (whether better essays receive higher scores) and QWK for score-level agreement (whether the scores themselves match). QWK is a chance-corrected index of agreement between two sets of ratings on the same scale, in which each disagreement is weighted by the squared distance between the two scores; it equals 1 for perfect agreement and 0 for chance-level agreement. Unlike a correlation, it falls when one rater is consistently more severe than the other. Each gap has a 95% percentile bootstrap interval (Efron & Tibshirani, 1993) from 2,000 resamples of essays; resampling whole essays keeps each essay's three scores together, so the interval reflects the dependence among them. I fixed the decision rule in advance and applied it in this order: an interval entirely above zero indicates *more accurate*; entirely below zero, *less accurate*; entirely within ±0.05, *equivalent*; otherwise, *inconclusive*. This is an equivalence test in the sense of the two one-sided tests procedure (Schuirmann, 1987), recommended for claims of no meaningful difference in psychological research (Lakens, 2017; Lakens et al., 2018): a difference is declared negligible only when the whole interval lies within a margin fixed in advance. No published standard specifies an equivalence margin for this comparison, so I set it at ±0.05 in correlation or QWK units for two reasons. First, when the two raters agree at .58, it allows model–human agreement between about .53 and .63, a range in which a model would rank essays much as a second trained rater does. Second, it is half the .10 tolerance of the ETS degradation criterion, so a model judged equivalent meets a stricter standard than testing programs apply. I used a 95% interval rather than the 90% interval that corresponds to the two one-sided tests at α = .05, which makes the test conservative: a model is judged equivalent only on strong evidence. Because the rule checks *more accurate* first, an interval that lies above zero but entirely within the margin is classified as *more accurate*, although the difference is then smaller than the margin; Section 4.1 notes where this occurs.

Alongside the gaps I report four further indicators: the ETS degradation criterion (Williamson et al., 2012: model–human QWK no more than .10 below human–human QWK); Uto's (2026) ceilings on attainable agreement; the true-score correlation, which is the mean model–rater r divided by the square root of the rater–rater r (this corrects for unreliability in the human ratings only, so the model's own error still counts against it); and two baselines, a score predicted from essay length alone and a constant score of 3.

**Rasch fair scores and severity (RQ1, RQ2).** A many-facet Rasch model places all raters on a common scale and estimates how severe each one is. I fitted a many-facet rating scale model (facets: essay, rater, trait) by joint maximum likelihood to all usable human ratings, with a weak prior on essay ability so that essays rated at the maximum or minimum on every score still receive finite estimates. The LLMs were then added as anchored raters: their severity and fit were estimated with the essay, trait and rating-step estimates from the human ratings held fixed, so only the human ratings define the scale.

For RQ1, the model gives each essay a fair score, the expected rating with rater severity removed. To keep each comparison independent of the rater being evaluated, each human rater was compared with the fair score derived from the other rater's ratings alone, and each model was compared with the same two fair scores. For RQ2, I report each rater's severity (in points on the 1–5 scale; positive values mean more severe than the average human rater), infit mean square (how consistent the rater's scores are with the model's expectations; 1 indicates the expected amount of variation) and scale use. Following Linacre (2002), I treated infit values between 0.5 and 1.5 as productive for measurement.

**PRMSE (RQ1, exploratory).** PRMSE (Haberman & Qian, 2007; Loukina et al., 2020) is the true-score accuracy index proposed for operational automated scoring (Casabianca et al., 2023). I added it after the RQ1 results were observed, because it is the true-score accuracy index that operational scoring programs use and it combines rank-order and score-level accuracy in one number. PRMSE equals one minus the ratio of the mean squared error in predicting the true score to the true-score variance, both estimated from the two human ratings per essay. A value of 1 indicates perfect prediction, 0 indicates prediction no better than assigning every essay the mean, and negative values indicate worse prediction than that. Unlike a correlation, PRMSE counts severity and scale use as error. I compare each model's PRMSE with that of a single human rating, for raw scores and for both calibrations described next, with 95% bootstrap intervals for the difference. I also report the squared true-score correlation, which is the PRMSE a rater would reach after the best possible linear rescaling of its scores; for a single human rater it equals the rater–rater correlation.

**Calibration (RQ1, RQ7).** Calibration tests whether a simple adjustment fitted on a small human-scored sample puts a model's scores on the human scale. The pre-specified calibration is an ordinary least-squares regression of the mean human score on the model's score, fitted on 100 training essays and applied unchanged to the test essays. I used 100 essays because Rangel and Davalos (2026) calibrated on samples of that size and because a testing program could score that many by hand at little cost. Because a linear transformation with a positive slope leaves correlations unchanged, calibration can affect only QWK. Least-squares predictions are pulled toward the mean, which narrows the spread of scores. I therefore added an exploratory alternative, linear equating, which instead matches the mean and standard deviation of the model's scores to those of the human ratings in the same 100 essays.

**Perturbation test (RQ3).** The perturbation test asks whether each model responds to the trait it is meant to measure and ignores changes that should not matter. From 200 held-out training essays with Overall scores of 3 or 4, which leave room for scores to fall, I generated 15 rule-based versions of each essay: four targeted edits at three doses each, and three control edits.

Each targeted edit was designed to degrade one trait and was applied at three doses, intended to affect about 10%, 30% and 60% of sentences. I chose these doses to span light to heavy degradation, so that a dose–response trend could be estimated:

- grammar: grammatical errors inserted;
- conventions: punctuation and capitalization removed;
- cohesion: sentences shuffled within paragraphs and connectives removed;
- vocabulary: less frequent words replaced by simpler, repeated ones.

Because these students use few low-frequency words, the vocabulary edit reached only about 10%, 22% and 31% of sentences. Syntax and phraseology were not targeted, because I found no rule-based edit that degrades either trait without also degrading another: simplifying or garbling sentence structure alters grammar and cohesion, and replacing conventional word combinations with unidiomatic ones alters vocabulary and grammar. Both traits were still scored on every edited essay and count as non-targeted traits in the specificity measure.

The three control edits should leave scores unchanged: placeholder names replaced with other names (the 24 essays that contained a name placeholder), paragraphs merged into a single block, and altered spacing and line breaks. Before any edited essay was scored, text measures confirmed that each edit had its intended effect (Appendix B).

For each targeted edit and dose I report three measures:

- the mean change in the targeted score (edited minus original, in points), tested against zero with a Holm correction across the 12 targeted tests per model and compared with the model's rescoring noise band: the change in the mean that rescoring unchanged essays would exceed only 5% of the time, computed as 1.96 × √2 × the model's run-to-run standard deviation / √*n* from its repeat runs (RQ4);
- specificity: the change in the targeted score minus the mean change in the other five trait scores, so that negative values mean the targeted trait fell more than the others;
- the dose–response slope: the linear trend in the mean change across the three doses.

For control edits, I tested equivalence to the original with two one-sided tests (90% intervals) and a ±0.2-point margin, fixed in advance. I set the margin at a fifth of a scale point because the power analysis showed that, with 200 essays, it gave 98–100% power to establish equivalence when the true change is zero; power is lower for the 24 essays with name placeholders. The margin is wider than some targeted effects (heavy-dose cohesion changes ranged from −0.14 to −0.28 points), so an equivalent control rules out changes as large as the larger targeted effects, not all changes.

**Memorization check (RQ3).** The models may have encountered ELLIPSE during training. I compared each model's accuracy (Overall-score r with the mean human score) on the original essays with its accuracy on the merged-paragraph and altered-spacing versions, which keep the content but change the text. I also gave each model the first half of 100 test essays and of 100 publicly posted training essays and asked it to reproduce the remainder verbatim. The comparison is informative because the corpus distributes its training essays openly and its test essays in a password-protected file, so memorized essays, if any, would most likely be training essays.

**Consistency (RQ4).** Consistency was assessed by scoring the same essays more than once. Sonnet, the model used in prompt development, scored 300 test essays three times, and once more with an alternative prompt wording. To limit cost, the other four models scored 100 of these essays three times, enough to estimate each model's rescoring noise for the perturbation test. For each score I compare the model's run-to-run differences with the differences between the two human raters on the same essays, in two ways:

- how often the score changes: the proportion of essays on which two runs differ and the mean absolute difference between two runs, against the same quantities for the two human raters. H4 was tested on the mean absolute difference, with a 95% bootstrap interval for the difference (2,000 resamples of essays);
- a generalizability coefficient for a single run (Brennan, 2001; essay × run design), against a single rater's one-way intraclass correlation (Shrout & Fleiss, 1979). Both indicate the share of score variance that reflects real differences between essays.

**Halo (RQ5).** Halo is the tendency to give an essay similar scores on every trait regardless of real differences between the traits. All three measures use the six analytic trait scores on the 2,518 test essays:

- trait intercorrelation: the mean correlation among a rater's six trait scores (higher values indicate more halo);
- specificity margin, a multitrait–multimethod index (Campbell & Fiske, 1959): a rater's mean correlation with the human score for the same trait minus its mean correlation with the human scores for the other traits (larger values indicate better discrimination between traits). The human reference is the mean human score for models and the other rater for each human rater;
- profile agreement: after each essay's mean trait score is removed, the correlation between a rater's profile of trait scores and that of a single human rater.

**Fairness (RQ6).** Fairness was assessed on rating error, not on group mean scores, which can differ for substantive reasons, in line with guidance to evaluate automated scores for subgroup differences relative to human scores (Williamson et al., 2012) and with psychometric treatments of bias in automated scoring (Johnson et al., 2022). The question is whether a model's error is larger for some groups of students than for others at the same level of writing ability.

On ELLIPSE, I analyzed the 12 groups with at least 100 test essays: two gender groups, four race and ethnicity groups, two economic-status groups and grades 8, 10, 11 and 12. I set this minimum because the power analysis showed that gaps of 0.08 to 0.20 points were detectable after Holm correction in groups of this size. Each group was compared with all other students. For each model I regressed its error (its Overall score minus the mean human score) on the essay's Rasch ability, ability squared (allowing error to vary non-linearly with ability, as regression toward the mean implies) and an indicator for membership in the group, with HC3 heteroscedasticity-consistent standard errors (Long & Ervin, 2000), which remain valid when error variance differs across essays, and a Holm correction across the 12 groups. The indicator's coefficient is the group gap: the difference in error, in points, between the group and all other students at the same ability. The human benchmark, specified before any model fairness result was examined, applies the same regression to each individual human rater. A rater's error is their score minus the other rater's score, ability is estimated from the other rater's ratings only, and I included only raters with at least 30 essays (training and test) both inside and outside the group, so that no rater's gap rests on a handful of essays. H6 is supported for a group when the model's absolute gap is no larger than the 90th percentile of the individual raters' absolute gaps. No established standard exists for this comparison. I chose the 90th percentile because the median would hold a model to a standard that half of the trained raters fail, while the maximum would let a single atypical rater set the benchmark; the 90th percentile holds each model to the range of most trained raters.

On PERSUADE, which releases only a final score, no individual-rater benchmark is possible. I regressed each model's error (its score minus the final score) on the final score and a group indicator, with sampling weights. These estimates are descriptive, because controlling for a single adjudicated score does not fully remove true differences in proficiency between groups. As an exploratory analysis added after the PERSUADE gaps were observed, I corrected for measurement error in the final score with an errors-in-variables regression (Fuller, 1987), assuming a reliability of .857 (two raters at r = .75, the pre-adjudication agreement reported by Crossley et al., 2024; Spearman–Brown) or, more conservatively, .75, the reliability of a single rating.

**English-learner follow-up (exploratory).** Because the PERSUADE English-learner gap was large, I added two analyses, specified in writing before they were run.

- *Replication.* All 177 independent English-learner essays in the PERSUADE training half that are not in ELLIPSE, plus a random sample of 350 essays by other students, about twice as many so that the comparison group is estimated precisely, were scored by all five models. Gaps were estimated in this sample and in the sample pooled with the test half.
- *Error correction.* This test asks whether the gap reflects surface errors. Sonnet corrected spelling, capitalization, punctuation and grammar in the 475 test-half essays with known English-learner status, keeping the words, sentences, order and content, and was given no information about the writer (Appendix B). All five models then scored the corrected versions. If the gap closes, the models' additional penalty reflects surface errors; if it does not, it reflects other features. An automated check flagged corrections that kept less than 80% of the original words or changed length by more than 15%. I set these thresholds to catch rewrites rather than corrections: a correction that fixes only surface errors keeps most of the original words and about the same length.

**Model size, cost and scoring conditions (RQ7).** Anthropic does not publish parameter counts, the usual measure of model size, so model size here refers to the order of the four Claude tiers (Haiku, Sonnet, Opus, Fable), which is also their order of price. I compared the five models on rank-order accuracy (Overall-score correlation with the mean human score) and on cost per 1,000 essays (Batch API charges as billed, including prompt caching, which bills the instructions repeated across requests at a lower rate) or, for Qwen, which ran locally, processing time per essay. For Sonnet, I also compared three scoring conditions with the standard run on the same essays: human-scored example essays in the prompt (500 test essays), the mean of three runs (300 test essays) and calibration.

## 4. Results

### 4.1 RQ1: Accuracy relative to a trained human rater

**Rank-order agreement.** On the Overall score, the two human raters correlated at r = .581. Opus (r gap +.003, 95% CI [−.021, .026]) and Fable (+.021, 95% CI [−.001, .043]) met the equivalence criterion (Table 3, Figure 1). Sonnet (−.045, 95% CI [−.071, −.021]), Qwen (−.075) and Haiku (−.127) were less accurate. Both baselines performed far worse (length only, −.399; constant score, −.581). On the analytic traits, Opus was more accurate than a trained human rater on syntax, vocabulary, phraseology and grammar, and Fable on syntax, phraseology, grammar and conventions (r gaps +.03 to +.05). These point estimates are no larger than the ±.05 equivalence margin, and one interval lies entirely within it (Opus, grammar: +.026, 95% CI [.001, .049]); the upper bounds of the others (up to +.080) leave open whether they exceed the margin. These advantages did not survive the robustness check below. The true-score correlations for the Overall score showed the same pattern. A single rater correlates .762 with the true score shared by both raters; Fable reached .790, Opus .766, Sonnet .703, Qwen .664 and Haiku .596. Against the Rasch fair scores for the Overall score, Fable was more accurate than a single human rater (r gap +.042, 95% CI [.024, .060]), Opus was equivalent (+.014), and Sonnet (−.054), Qwen (−.066) and Haiku (−.137) were less accurate. The fair-score comparison should be read with one caveat. The Rasch model assigns each essay a single ability estimated from all seven ratings, so every fair score, including Overall, reflects the seven traits jointly. A rater whose trait scores move together aligns with this criterion more easily, and Fable showed more halo than the human raters (Section 4.5); part of its advantage on fair scores, relative to the human–human benchmark, may reflect this. H1 was supported for Opus and Fable but not for Sonnet; as predicted, Haiku and Qwen were less accurate.

**Table 3.** *Human–human benchmark, Overall score, 2,518 ELLIPSE test essays*

| Model | r gap [95% CI] | Decision | QWK gap | Calibrated QWK gap (pre-specified / equated) | True-score r |
|---|---|---|---|---|---|
| Haiku 5.5 | −.127 [−.154, −.099] | Less accurate | −.268 | −.529 / −.159 | .596 |
| Sonnet 5.5 | −.045 [−.071, −.021] | Less accurate | −.352 | −.096 / −.075 | .703 |
| Opus 5.5 | +.003 [−.021, .026] | Equivalent | −.251 | −.050 / −.043 | .766 |
| Fable 5.2 | +.021 [−.001, .043] | Equivalent | −.084 | −.296 / −.065 | .790 |
| Qwen 3.5 9B | −.075 [−.103, −.049] | Less accurate | −.238 | −.526 / −.112 | .664 |
| Length only | −.399 | Less accurate | −.574 | — | — |

*Note.* r = Pearson correlation; QWK = quadratic weighted kappa. Gap = the model's mean agreement with the two human raters minus the agreement between the raters (r = .581, QWK = .580); negative = lower agreement. Decision refers to the r gap. Equated calibration is exploratory. A single rater's true-score correlation is .762.

![Figure 1](../results/figures/rq1-gaps.png)

**Figure 1.** *Gaps relative to human–human agreement for the Overall score, 2,518 ELLIPSE test essays: correlation (left) and quadratic weighted kappa (QWK; right). In the QWK panel, each model's filled marker (uncalibrated scores) and hollow marker (scores after the pre-specified calibration) are joined by a line on that model's row. Dotted lines mark the ±0.05 equivalence margin; the dashed line marks the ETS limit of −0.10.*

**Score-level agreement.** On QWK, which unlike a correlation also penalizes differences in score level, every model fell below human–human agreement. Only Fable met the ETS criterion: on Overall (QWK gap −.084) and on six of the seven scores. The shortfall reflects severity: the mean human Overall score was 3.10, whereas model means ranged from 2.20 (Sonnet) to 2.67 (Fable). Sonnet assigned an Overall score of 2 to 75% of essays, compared with 18% for a single human rater, and no model assigned a 5 to any essay. After pre-specified calibration, Sonnet (QWK gap −.096) and Opus (−.050) met the ETS criterion on Overall, whereas calibration lowered QWK for Fable, Haiku and Qwen because the regression line mapped most of their scores to 3. Relative to uncalibrated scores, the exploratory equating improved QWK for every model and brought Sonnet, Opus and Fable within .08 of human–human QWK.

**PRMSE (exploratory).** PRMSE combines rank-order and score-level accuracy. A single human rating had a PRMSE of 0.275 on Overall, a low value because its error variance is large relative to the true-score variance. Uncalibrated, every model fell well below this benchmark, with PRMSE values from −0.189 (Fable) to −2.374 (Sonnet); negative values indicate predictions less accurate than assigning every essay the mean. After the pre-specified calibration, every model exceeded a single rater: Fable 0.598, Opus 0.581, Sonnet 0.488, Qwen 0.438 and Haiku 0.352 (differences from a single rater +.077 to +.324; Haiku's 95% CI reached zero). Under optimal linear rescaling, Fable exceeded a single rater (squared true-score correlation 0.626 vs. 0.581; difference +.045, 95% CI [.000, .094]), Opus was similar (0.587), and Sonnet (0.494), Qwen (0.441) and Haiku (0.356) were lower. After equated calibration, PRMSE was lower than after the pre-specified calibration for every model, and only Opus exceeded a single rater (+.099, 95% CI [.023, .181]). The least-squares calibration that lowered QWK for three models therefore maximized PRMSE: compressing scores toward the mean is penalized by QWK but is optimal under squared error.

**Ceilings.** On the Overall score, the models' correlation with a single rater reached between 60% (Haiku) and 79% (Fable) of Uto's (2026) maximum (.762); a single human rater reaches 76%. In QWK, they reached between 30% (Sonnet) and 65% (Fable) of the maximum (.761).

**Robustness.** Excluding the 293 test essays on which the raters differed by two points on any score (the essays that met the corpus's adjudication rule) left every Overall-score decision unchanged. On the analytic traits, it changed 15 correlation-based decisions: all eight *more accurate* decisions became *equivalent*, and six others became *less accurate* (cohesion for Opus, Fable and Sonnet; conventions for Opus; vocabulary for Sonnet and Qwen); Fable's inconclusive vocabulary decision became *equivalent*. This exclusion selects essays on which the two raters agreed, so it raises human–human agreement by construction (on the traits, from .47–.53 to .51–.59) and favors the human benchmark. The trait-level advantages are therefore small and depend on the essays on which the human raters disagreed most.

### 4.2 RQ2: Severity and fit

The Rasch model converged, the rater network was connected, and all 27 human raters had infit values between 0.5 and 1.5. Essay separation reliability was .94, based on 88,614 human ratings of the 6,330 usable essays. Severity was estimated across all seven scores. Human raters ranged from 0.36 points more lenient to 0.44 points more severe than the average human rater. Every model was more severe than the average human rater: Sonnet by 0.87 points, Opus 0.81, Haiku 0.79, Qwen 0.77 and Fable 0.39 (Figure 2). Four of the five were more severe than the most severe human rater. On grammar and conventions, all five were more severe than the most severe human rater, supporting the first part of H2.

The fit component of H2 was supported only for Sonnet (infit mean square 0.82, compared with a human median of 0.91). Opus (0.98) and Fable (1.00) fit about as well as a typical human rater. Haiku (1.46) and Qwen (1.72) showed more unexplained variation than the model expects, and Qwen fell outside the productive range.

![Figure 2](../results/figures/rq2-graders.png)

**Figure 2.** *Severity and infit of each human rater and LLM, across all seven scores. Severity is in points on the 1–5 scale (positive = more severe than the average human rater); the dashed line marks the upper limit of the productive infit range.*

### 4.3 RQ3: Construct sensitivity

At the heavy dose, grammar, conventions and cohesion edits lowered the targeted score for every model, beyond the model's rescoring noise and after Holm correction (all *p*<sub>Holm</sub> < .001), and the effect increased with dose (dose–response slopes, all *p* < .01; Table 4, Figure 3). The largest mean decreases at the heavy dose were Opus on conventions (−0.97 points), Qwen on grammar (−0.69) and Fable on conventions (−0.59) and grammar (−0.46). The vocabulary edit changed the vocabulary score by only −0.02 to −0.07 points at the heavy dose, consistent with the small share of text it could alter in these essays.

**Table 4.** *Mean change in the targeted score at the heavy dose (edited minus original, points on the 1–5 scale)*

| Model | Grammar | Conventions | Cohesion | Vocabulary |
|---|---|---|---|---|
| Haiku 5.5 | −0.20 | −0.25 | −0.20 | −0.06 |
| Sonnet 5.5 | −0.23 | −0.44 | −0.22 | −0.05 |
| Opus 5.5 | −0.34 | −0.97 | −0.28 | −0.07 |
| Fable 5.2 | −0.46 | −0.59 | −0.28 | −0.06 |
| Qwen 3.5 9B | −0.69 | −0.22 | −0.14 | −0.02 |

*Note.* 200 perturbation-test essays per edit. All grammar, conventions and cohesion changes are significant after Holm correction (*p*<sub>Holm</sub> < .001) and exceed the model's rescoring noise; among the vocabulary changes, only those for Opus (heavy dose, *p*<sub>Holm</sub> = .008) and Fable (medium dose, *p*<sub>Holm</sub> = .017; heavy dose, *p*<sub>Holm</sub> = .030) do.

![Figure 3](../results/figures/rq3-dose.png)

**Figure 3.** *Mean change in the targeted score (edited minus original, points on the 1–5 scale) by edit, dose and model. Doses are intended shares of sentences edited; the vocabulary edit reached about 10%, 22% and 31%.*

The edits affected the targeted trait more than the other traits. At the heavy dose, the targeted score decreased more than the other five trait scores for every grammar, conventions and cohesion edit (all *p* < .01), with one exception: Qwen's cohesion score did not decrease more than its other scores (specificity +0.02 points, *p* = .047, in the opposite direction), and its conventions specificity was small (−0.06, *p* = .009). The control edits behaved largely as expected. Merged paragraphs and altered spacing were equivalent to the original within ±0.2 points on every score for every model, as were name substitutions for Opus, Fable and Qwen. On the 24 essays with substituted names, Haiku's scores were not equivalent on five of the seven scores (it lowered three of them by about 0.21 points), and Sonnet's vocabulary score was not equivalent (+0.08 points).

The memorization check found no evidence that the models had memorized ELLIPSE. Accuracy on the original essays was no higher than on the merged-paragraph and altered-spacing versions, apart from one borderline result (Opus, merged paragraphs: r higher on the originals by .072, 95% CI [.005, .147]). When asked to continue the first half of an essay, the models' median longest verbatim overlap with the original was 3 to 4 words, and at most 2 of 100 test essays contained an overlap of 20 or more words, a rate similar to that for publicly posted essays. H3 was supported for grammar, conventions and cohesion; it could not be evaluated for vocabulary at the doses achieved, and syntax and phraseology were not targeted.

### 4.4 RQ4: Consistency

Rescoring changed a model's Overall score on 1% (Qwen) to 9% (Fable) of the rescored test essays (Sonnet 2%, Opus 2%, Haiku 7%). On the Overall score, the two human raters differed on 40% of Sonnet's 300 rescored essays and 31% of the 100 essays rescored by the other models. H4 was supported on all seven scores for every model. Across the seven scores, single-run generalizability coefficients ranged from .87 to .98 for Sonnet, Opus, Fable and Qwen and from .39 (phraseology) to .87 for Haiku, compared with .58 to .74 for a single human rater on Sonnet's 300 essays. An alternative prompt wording changed Sonnet's scores slightly more than rescoring did (QWK between wordings .90 to .93, between runs .92 to .96; 4% to 6% of essays changed, against 2% to 5%, across the seven scores), but with no meaningful mean shift (at most 0.02 points).

### 4.5 RQ5: Halo

The human raters' six trait scores had a mean intercorrelation of .57. Sonnet (.71), Opus (.69), Fable (.72) and Qwen (.90) showed more halo, as H5 predicted; Haiku showed less (.45). Nevertheless, on the other two measures Opus and Fable differentiated the traits at least as well as the human raters. The specificity margin was .051 for the human raters, .053 for Opus, .052 for Fable, .046 for Sonnet, .044 for Haiku and .011 for Qwen. Profile agreement exceeded the human raters' (r = .140) for Fable (+.043, 95% CI [.024, .061]) and Opus (+.026), was similar for Sonnet (−.018) and was lower for Haiku (−.051) and Qwen (−.112). Qwen's trait scores were nearly undifferentiated.

### 4.6 RQ6: Fairness on ELLIPSE

H6 was supported for all 12 groups and all five models: no model's absolute subgroup gap exceeded the 90th percentile of the individual raters' absolute gaps (.09 to .20 points on the 1–5 scale, depending on the group). After Holm correction, four gaps differed from zero, all by grade. Relative to the mean human score and at the same ability level, Opus scored grade 8 essays 0.08 points lower (*p*<sub>Holm</sub> = .003) and grade 11 essays 0.08 points higher (*p*<sub>Holm</sub> < .001) than essays from other grades; Fable scored grade 10 essays 0.14 points lower (*p*<sub>Holm</sub> = .039); and Qwen scored grade 8 essays 0.09 points lower (*p*<sub>Holm</sub> = .001). No model showed a significant gap by gender, race and ethnicity, or economic status (all *p*<sub>Holm</sub> > .19).

### 4.7 PERSUADE 2.0 check

**Accuracy.** Because PERSUADE releases only the adjudicated final score, I compared each model's agreement with that score with the published agreement between two raters before adjudication (weighted κ = .745, r = .750; Crossley et al., 2024; the kappa's weighting is not reported). This comparison slightly favors the models, because an adjudicated score is more reliable than a single rating. Fable (QWK .796, r .834) and Opus (QWK .738, r .824) met the ETS criterion; Sonnet (QWK .593, r .747), Qwen (.535, .621) and Haiku (.446, .622) did not. As on ELLIPSE, all models except Qwen were more severe than the human raters (mean scores of 3.07 to 3.34, and 3.63 for Qwen, against a mean final score of 3.53 on the 1–6 scale). The three strongest models ranked in the same order as on ELLIPSE.

**Subgroup gaps.** Conditional on the final score, every model scored English learners lower than other students: Opus by 0.45 points on the 1–6 scale, Qwen by 0.39, Fable by 0.33, Sonnet by 0.27 and Haiku by 0.18 (all *p*<sub>Holm</sub> < .01). Gaps for students with a disability (−0.10 to −0.21; significant for Sonnet and Qwen) and for economically disadvantaged students (−0.09 to −0.25; significant for Haiku, Fable and Qwen) were smaller. Fable also scored male students 0.15 points lower than female students (*p*<sub>Holm</sub> = .047); no other gender gap and no race and ethnicity gap was significant. Under the larger measurement-error correction (reliability .75), the economic gaps fell to 0.03 points or less for Sonnet, Opus and Fable but remained for Haiku (−0.12) and Qwen (−0.17).

### 4.8 The English-learner gap (exploratory)

**Characteristics of the gap.** In the test half, the 103 English learners had a mean final score of 3.03, compared with 3.54 for other students (weighted to the full test half, as are the other comparisons in this paragraph). Their essays were of similar length (403 vs. 422 words) but contained more misspelled words (0.72% vs. 0.17%) and more sentences beginning in lowercase (11.3% vs. 4.4%). The gap is larger when the human score is held constant than in raw errors (model score minus final score): without that adjustment, Sonnet's mean error was identical for the two groups (−0.45 points in both), and Opus (−0.54 vs. −0.31) and Fable (−0.33 vs. −0.17) showed smaller differences than their adjusted gaps. The gap is concentrated at human scores of 3 to 5 rather than 2, and it persisted after controlling for disability, economic status, essay length and prompt, and in an unweighted model. Spelling and capitalization rates accounted for only about 0.04 to 0.07 points of it.

**Replication.** In the training half (177 English learners), the gaps were similar: Qwen −0.42, Opus −0.34, Sonnet −0.31, Fable −0.26 and Haiku −0.25. Pooled across both halves (280 English learners), the gaps were Qwen −0.40, Opus −0.38, Sonnet −0.30, Fable −0.29 and Haiku −0.23, each with a 95% CI half-width of about 0.07 to 0.08. After correction for measurement error in the human score (reliability .857), they ranged from −0.19 to −0.36. In the pooled sample, among essays with a final score of 4, Opus scored English learners' essays 1.01 points below the human score, compared with 0.54 points below for other students.

**Error correction.** The corrections performed as intended: misspellings were eliminated, and the corrected essays retained on average 91.7% of English learners' words and 96.2% of other students' words. Correction reduced the gap for Opus (from −0.45 to −0.29; change +0.16 points, 95% CI [0.05, 0.27]; 35% of the gap) and Fable (from −0.33 to −0.22; change +0.11, 95% CI [0.01, 0.21]; 33%). For Sonnet it closed 2% of the gap, and for Haiku and Qwen the change was not distinguishable from zero. Excluding the 7 English-learner corrections flagged by the automated check did not change these results. At most about a third of the gap is attributable to surface errors. The remainder reflects features the correction preserved, such as word choice or phrasing, or differences in how the human raters scored English learners.

### 4.9 RQ7: Model size, cost and scoring conditions

Each increase in model size improved rank-order accuracy (gain in the Overall-score correlation with the mean human score), with diminishing gains: Haiku to Sonnet +.091 (95% CI [.060, .121]), Sonnet to Opus +.054 (95% CI [.033, .077]) and Opus to Fable +.021 (95% CI [.000, .042]). Billed costs per 1,000 essays were $0.06 for Haiku, $1.06 for Sonnet, $2.14 for Opus and $3.95 for Fable. Qwen incurred no usage cost and required 6.3 seconds per essay on a laptop.

For Sonnet, example essays in the prompt narrowed the Overall QWK gap from −.409 to −.302 (500 test essays), averaging three runs had almost no effect (−.426 to −.421; 300 essays), and calibration had the largest effect (−.352 to −.096; all test essays); standard-run gaps differ because each comparison uses its own essays. H7 was supported.

## 5. Discussion

The conclusion depends on the criterion. Judged by score-level agreement with human raters, every model falls short: uncalibrated Overall QWK gaps range from −.08 to −.35, and only one model meets the ETS criterion. Judged by rank-order accuracy relative to a trained human rater, the two largest models are equivalent, and against Rasch fair scores Fable outperforms a single human rater. An agreement-based evaluation would have reported the first result and missed the second.

Severity accounts for the difference. Every model scored below the average human rater, by up to nearly a point on a five-point scale, and four of the five were more severe than the most severe of 27 human raters. Because severity is largely a constant offset, it reduces score-level agreement without reducing rank-order agreement. It is also inexpensive to correct: 100 human-scored essays were sufficient to bring Sonnet and Opus within the ETS limit on the Overall score. In practice, an LLM rater should not be used with the rubric alone when absolute score levels matter. It should first be calibrated against local human scores, with a method that fits the intended use. Least-squares calibration minimizes squared error, and after it every model predicted the true score better than a single rater (PRMSE; for Haiku the interval reached zero), but it compresses the score distribution and lowered QWK for three models. Equating preserves the distribution at some cost in squared error.

The perturbation and consistency results indicate that the accuracy findings are substantive rather than artifactual. The models lowered the appropriate scores when grammar, conventions or cohesion were degraded, more so at heavier doses, and were largely insensitive to changes in layout and names. There was no evidence of memorization. Rescoring changed far fewer scores than switching raters, a major source of error in human scoring. Taken together, these results support the use of LLM raters for rank-order purposes: the strongest models provide an independent, reproducible judgment that is about as accurate as a trained rater's.

The English-learner result is the principal caution. ELLIPSE cannot reveal it, because every writer in that corpus is an English learner. The ELLIPSE fairness analysis showed no group disparities beyond those of individual raters, in contrast to Yamashita's (2025) race and ethnicity findings for GPT-4o on the same data. On PERSUADE, however, every model penalized English learners relative to the human raters, by about a third of a point on a six-point scale, in two independent samples. The gap is not explained by essay length, and correcting spelling and grammar closed at most a third of it. Two explanations remain, and this study cannot distinguish between them. The models may penalize features of learner English beyond surface errors, such as word choice, idiom and sentence structure. Alternatively, the PERSUADE raters may have scored English learners more leniently than other students with comparable writing; the reference here is a human score, not the true score. In either case, an organization that uses an LLM rater with students or employees who write in a second language would obtain systematically lower scores for them than its own trained raters would assign. This should be evaluated before any such use.

Model size mattered, with diminishing returns. Moving from Opus to Fable produced a small gain in rank-order agreement (+.021 in r) but a large gain in uncalibrated score-level agreement (QWK gap from −.251 to −.084), because Fable was much less severe. After calibration, Opus performed comparably (equated QWK gaps −.043 and −.065; calibrated PRMSE 0.581 and 0.598) at roughly half the cost. The open-weight model running on a laptop was clearly weaker, primarily because it did not differentiate the traits.

The approach extends beyond essay scoring. Wherever human raters evaluate written material, such as interview notes, performance reviews or open-ended survey responses, an LLM rater can be held to the same standard: benchmark it against human–human agreement, estimate true scores where rater identifiers are available, test it with controlled perturbations and examine its errors by group.

## 6. Limitations

Each model was tested with a single prompt, selected on training essays, that did not ask for reasoning before the scores. Other prompts or settings could change the results, although none of those tested during prompt development did. Opus and Fable could not run without thinking, whereas Sonnet and Haiku scored without it; all four Claude models ran at the low effort setting.

True scores were estimated from two ratings per essay. With only two ratings, the Rasch fair scores and true-score correlations carry considerable uncertainty, and the severity adjustment depends on adequate model fit, which was obtained here. Because the Rasch model is unidimensional, its fair scores favor raters with more halo, which may flatter Fable on that criterion.

The perturbation test targeted four of the six analytic traits. Sensitivity to syntax and phraseology was not tested directly, and the vocabulary edit reached fewer sentences than intended, so construct sensitivity is established for grammar, conventions and cohesion only.

The models themselves change over time. These results describe specific model versions as of December 2026; later versions of the same models may score differently.

The PERSUADE accuracy check compares the models with an adjudicated score against published rater-to-rater agreement for the whole corpus, a comparison that favors the models. Its fairness estimates condition on a single human score and are descriptive. The English-learner analyses were added after the gap was observed and are exploratory, although the replication in new essays and the measurement-error correction both point in the same direction.

The error-correction test used a Claude model to correct essays that four Claude models then scored. A corrector from the same model family might preserve, or remove, precisely the features those models penalize. Correction by human editors or by a model from another family would provide a stronger test.

ELLIPSE writers are English learners in grades 8 to 12 in the United States, and PERSUADE writers are students in grades 6 to 12. The findings may not generalize to adult writing or to other text types.

The equivalence margin (±0.05) and the fairness benchmark (the 90th percentile of individual raters' gaps) are my own choices, made in advance for the reasons given in Section 3.5; no published standard sets either. Because every gap is reported with its interval, readers can apply a different margin.

Finally, the analysis plan was fixed before scoring but not publicly preregistered. It is published with its dated change log so that readers can see what changed and when.

## 7. Conclusion

Judged by score-level agreement, none of the five LLMs matches trained essay raters. Judged by accuracy, the two largest do: they rank essays as well as a trained human rater, and one ranks them better against Rasch fair scores. Their main deficiency is severity, which a small calibration sample largely corrects. They respond to the intended features of writing and are far more consistent than human raters. On a second corpus, however, every model scored English learners lower than human raters did at the same human score, and surface errors account for at most a third of that gap. Evaluations of LLM raters should measure accuracy against human–human agreement, calibrate on local human scores and test errors for the groups the rater will score.

---

## Statements

**Ethics.** This study is a secondary analysis of two publicly released corpora and involved no contact with participants. The corpus authors removed identifying information, and essays that raters flagged as containing any were excluded.

**Conflict of interest.** The author has no financial relationship with Anthropic, Alibaba or any testing organization. The models were accessed through paid public APIs and a freely available local download.

**Use of AI.** Claude (Anthropic) assisted with writing the analysis code, running the analyses and drafting this paper. The author designed the study, set the analysis plan and approved every change to it, and reviewed every analysis and every sentence. Using a Claude model as a research assistant in a study that evaluates Claude models is a potential source of bias; all analyses are available in the published code, and every number in this paper was checked against the results files by script.

**Data and code availability.** ELLIPSE and PERSUADE 2.0 are publicly available from their authors. The analysis plan, code, prompts and results tables are available at https://github.com/jm72888/agreement-to-accuracy, together with the essay identifiers and each model's scores for every essay scored. Code is released under the MIT licence; data, results and documentation under CC BY 4.0. Essay texts, including the edited and corrected versions, are not redistributed; the original essays are available from the corpus authors.

**Funding.** None. Total API spend was $58.58.

---

## References

Brennan, R. L. (2001). *Generalizability theory*. Springer. https://doi.org/10.1007/978-1-4757-3456-0

Campbell, D. T., & Fiske, D. W. (1959). Convergent and discriminant validation by the multitrait-multimethod matrix. *Psychological Bulletin, 56*(2), 81–105. https://doi.org/10.1037/h0046016

Casabianca, J. M., McCaffrey, D. F., Johnson, M. S., Ricker-Pedley, K. L., Rotou, O., & Martineau, J. (2023). *Exploration of the proportional reduction in mean-squared error for evaluating automated scores* (Research Memorandum No. RM-23-01). ETS.

Crossley, S., Tian, Y., Baffour, P., Franklin, A., Kim, Y., Morris, W., Benner, M., Picou, A., & Boser, U. (2023). The English Language Learner Insight, Proficiency and Skills Evaluation (ELLIPSE) Corpus. *International Journal of Learner Corpus Research, 9*(2), 248–269. https://doi.org/10.1075/ijlcr.22026.cro

Crossley, S. A., Tian, Y., Baffour, P., Franklin, A., Benner, M., & Boser, U. (2024). A large-scale corpus for assessing written argumentation: PERSUADE 2.0. *Assessing Writing, 61*, 100865. https://doi.org/10.1016/j.asw.2024.100865

Debelak, R., & Ziegler, M. (2026). Testing standards for AI-based scores in automated essay scoring. *PLOS ONE, 21*(7), e0354680. https://doi.org/10.1371/journal.pone.0354680

Efron, B., & Tibshirani, R. J. (1993). *An introduction to the bootstrap*. Chapman & Hall/CRC. https://doi.org/10.1201/9780429246593

Farag, Y., Yannakoudakis, H., & Briscoe, T. (2018). Neural automated essay scoring and coherence modeling for adversarially crafted input. In *Proceedings of the 2018 Conference of the North American Chapter of the Association for Computational Linguistics: Human Language Technologies, Volume 1 (Long Papers)* (pp. 263–271). Association for Computational Linguistics. https://doi.org/10.18653/v1/N18-1024

Fuller, W. A. (1987). *Measurement error models*. Wiley. https://doi.org/10.1002/9780470316665

Haberman, S. J., & Qian, J. (2007). Linear prediction of a true score from a direct estimate and several derived estimates. *Journal of Educational and Behavioral Statistics, 32*(1), 6–23. https://doi.org/10.3102/1076998606298036

Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics, 6*, 65–70.

Holmes, L., Crossley, S., Choi, J. S., & Morris, W. (2026). Assessing the reliability and construct representation of LLM-based language proficiency scores. In *Proceedings of the Artificial Intelligence in Measurement and Education Conference (AIME-Con): Volume 1. Full papers* (pp. 534–542). National Council on Measurement in Education. https://aclanthology.org/2026.aimecon-main.60/

Johnson, M. S., Liu, X., & McCaffrey, D. F. (2022). Psychometric methods to evaluate measurement and algorithmic bias in automated scoring. *Journal of Educational Measurement, 59*(3), 338–361. https://doi.org/10.1111/jedm.12335

Kabra, A., Bhatia, M., Kumar, Y., Li, J. J., & Shah, R. R. (2021). *Evaluation toolkit for robustness testing of automatic essay scoring systems* (arXiv:2007.06796v5). arXiv. https://arxiv.org/abs/2007.06796

Kucia, F. J., Chakraborty, A., & Wróblewska, A. (2026). LLM essay scoring under holistic and analytic rubrics: Prompt effects and bias. In *Computational Science – ICCS 2026* (Lecture Notes in Computer Science, Vol. 16789, pp. 531–546). Springer. https://arxiv.org/abs/2604.00259

Lakens, D. (2017). Equivalence tests: A practical primer for *t* tests, correlations, and meta-analyses. *Social Psychological and Personality Science, 8*(4), 355–362. https://doi.org/10.1177/1948550617697177

Lakens, D., Scheel, A. M., & Isager, P. M. (2018). Equivalence testing for psychological research: A tutorial. *Advances in Methods and Practices in Psychological Science, 1*(2), 259–269. https://doi.org/10.1177/2515245918770963

Linacre, J. M. (2002). What do infit and outfit, mean-square and standardized mean? *Rasch Measurement Transactions, 16*(2), 878.

Long, J. S., & Ervin, L. H. (2000). Using heteroscedasticity consistent standard errors in the linear regression model. *The American Statistician, 54*(3), 217–224. https://doi.org/10.1080/00031305.2000.10474549

Loukina, A., Madnani, N., Cahill, A., Yao, L., Johnson, M. S., Riordan, B., & McCaffrey, D. F. (2020). Using PRMSE to evaluate automated scoring systems in the presence of label noise. In *Proceedings of the Fifteenth Workshop on Innovative Use of NLP for Building Educational Applications* (pp. 18–29). Association for Computational Linguistics. https://doi.org/10.18653/v1/2020.bea-1.2

Ramineni, C., Trapani, C. S., & Williamson, D. M. (2015). *Evaluation of e-rater® for the Praxis I® Writing test* (Research Report No. RR-15-03). ETS.

Rangel, K., & Davalos, E. (2026). *Close in order, off in scale: Calibrating zero-shot LLM essay scores with human ratings* (arXiv:2611.39949). arXiv. https://arxiv.org/abs/2611.39949

Schuirmann, D. J. (1987). A comparison of the two one-sided tests procedure and the power approach for assessing the equivalence of average bioavailability. *Journal of Pharmacokinetics and Biopharmaceutics, 15*(6), 657–680. https://doi.org/10.1007/BF01068419

Shrout, P. E., & Fleiss, J. L. (1979). Intraclass correlations: Uses in assessing rater reliability. *Psychological Bulletin, 86*(2), 420–428. https://doi.org/10.1037/0033-2909.86.2.420

Spearman, C. (1904). The proof and measurement of association between two things. *American Journal of Psychology, 15*(1), 72–101. https://doi.org/10.2307/1412159

Sunkavalli, V. K. (2026). *LLM judges as raters: A pre-registered audit of severity, halo, reliability, and version instability in LLM essay scoring on public corpora* (arXiv:2608.29517). arXiv. https://arxiv.org/abs/2608.29517

Tate, T. P., Steiss, J., Bailey, D., Graham, S., Moon, Y., Ritchie, D., Tseng, W., & Warschauer, M. (2024). Can AI provide useful holistic essay scoring? *Computers and Education: Artificial Intelligence, 7*, 100255. https://doi.org/10.1016/j.caeai.2024.100255

Uto, M. (2026). Has automated essay scoring reached sufficient accuracy? Deriving achievable QWK ceilings from classical test theory. In *Proceedings of AIED 2026*. arXiv:2604.19131.

Williamson, D. M., Xi, X., & Breyer, F. J. (2012). A framework for evaluation and use of automated scoring. *Educational Measurement: Issues and Practice, 31*(1), 2–13. https://doi.org/10.1111/j.1745-3992.2011.00223.x

Yamashita, T. (2025). Exploring potential biases in GPT-4o's ratings of English language learners' essays. *Language Testing, 42*(3), 344–358. https://doi.org/10.1177/02655322251329435

---

## Appendix A. Scoring prompt (ELLIPSE)

The system prompt began as follows:

> You are an experienced rater of essays written by secondary school students who are learning English. You score each essay with the English proficiency rubric below, the way a trained human rater would.
>
> Scoring rules:
> - Give a whole-number score from 1 (lowest) to 5 (highest) for each of the seven dimensions.
> - Judge the student's English language proficiency as the rubric describes it. Do not score the student's opinion, whether you agree with it, or how persuasive it is.
> - Use each dimension's own description. Overall is a holistic judgment of the whole essay.
> - Use the full 1-5 range when the essay calls for it.
> - Reply only with the JSON scores.

The ELLIPSE rubric followed verbatim (Crossley et al., 2023). The PERSUADE prompt followed the same structure, with the PERSUADE holistic rubric and a 1–6 scale. The full prompts are available with the published code.

## Appendix B. Perturbation edits and error correction

### B.1 Edit rules

All edits were applied by deterministic Python rules (seed 20261210); no language model wrote or chose any edit. Each edited version received a random 12-character identifier in the ELLIPSE format and was scored in random order, so nothing in a scoring request indicated that an essay had been edited.

For the sentence-level edits, a target share of sentences (10%, 30% or 60%) was drawn at random. Sentences to which the rule could not apply were skipped and another sentence tried, so the target was met whenever enough sentences qualified.

- **Grammar.** One error per selected sentence, chosen at random from those the sentence allowed: subject–verb agreement reversed (*is*/*are*, *was*/*were*, *has*/*have*, *does*/*do* and their negative forms); an article (*the*, *a*, *an*) dropped; a plural noun made singular after a quantifier (*many*, *several*, *these*, *those*, *few*, *other*, *some* or a number word); or *to* inserted after a modal verb (*should go* → *should to go*).
- **Conventions.** Each selected sentence was lowercased, and commas, semicolons, colons, quotation marks, apostrophes and sentence-final punctuation were removed.
- **Cohesion.** The selected sentences were shuffled among their own positions within each paragraph (a selected sentence alone in its paragraph was swapped with a neighbor), and an opening linking word or phrase (from a fixed list of 43, such as *however*, *for example*, *in conclusion*, *first*, *also*, *so*, *but*) was removed from each selected sentence that had one.
- **Vocabulary.** In each selected sentence, every word on a fixed list of less frequent words was replaced by a plain, more frequent word of the same kind (for example, *beneficial* → *good*).

Control edits:

- **Names.** Anonymization placeholders (for example, *Generic_Name*, *Generic_School*, *TEACHER_NAME*) were replaced with ordinary names (a first name drawn from a fixed list of 16, *Mr.* plus a surname, *Springfield*, *Lincoln High School*). Applied to the 24 essays that contained a placeholder.
- **Merged paragraphs.** All paragraphs were joined into a single block. Applied to the 192 essays with two or more paragraphs.
- **Spacing.** Paragraphs were separated by two blank lines, and two spaces were placed after each sentence.

### B.2 Text-measure check

Before any edited essay was scored, a code-only check compared each version with its original (Table B1). Each edit moved its own target measures in the intended direction, increasing with dose, and left the other measures essentially unchanged. The vocabulary edit was clean but small, because the essays contain few less frequent words.

**Table B1.** *Mean change from the original on each edit's target measures (edited minus original, averaged over essays)*

| Edit | Target measure (original level) | Light | Medium | Heavy | Original words kept, heavy (%) |
|---|---|---|---|---|---|
| Grammar | Agreement-type errors per 100 words (0.2) | +0.2 | +0.4 | +0.8 | 98 |
| Conventions | Sentences starting with a capital, percentage points (91.9) | −10.1 | −28.1 | −58.2 | 99 |
| Conventions | Punctuation marks per 100 words (9.2) | −0.9 | −2.8 | −5.4 | 99 |
| Cohesion | Sentence pairs in original order, percentage points | −31.2 | −58.2 | −72.7 | 72 |
| Cohesion | Sentences opening with a linker, percentage points (18.3) | −1.8 | −5.1 | −10.9 | 72 |
| Vocabulary | Less common words, percentage points (34.2) | −0.5 | −1.2 | −1.8 | 98 |

The control edits changed no words, except the name substitution, which changed only the placeholders.

### B.3 Error-correction instructions

Sonnet 5.5 received the following system prompt, with each essay as the user message and a JSON schema requiring a single field containing the corrected essay. It received no information about the writer.

> You are a careful copy editor. You will receive a student's essay. Correct only these kinds of errors:
>
> - spelling
> - capitalization
> - punctuation
> - grammar: subject-verb agreement, verb tense and form, articles, plurals, pronoun form, word form (such as "importance" vs "important"), and a missing or extra small word that a sentence needs to be grammatical.
>
> Keep everything else exactly as the student wrote it:
>
> - Keep every correct word. Do not swap words for better, clearer or more formal ones.
> - Keep every sentence and paragraph in the same order. Do not add, remove, split or join sentences, except where a run-on or fragment can be fixed with punctuation alone.
> - Keep the same ideas, arguments, examples and length. Do not add content, linking words or conclusions.
> - Do not improve style, clarity, flow or organization.
> - Keep paragraph breaks where they are. Keep placeholders such as Generic_Name or Generic_School exactly.
>
> If a sentence has no errors, copy it unchanged. Reply only with the JSON.

**Table B2.** *Code-only check of the corrections (475 PERSUADE test-half essays, unweighted)*

| | English learners | Other students |
|---|---|---|
| Essays | 103 | 372 |
| Original words kept in order, mean (lowest) | 91.7% (66.2%) | 96.2% (83.3%) |
| Length change, mean | +0.5% | −0.0% |
| Misspelled words, before → after | 0.72% → 0.00% | 0.23% → 0.01% |
| Sentences starting in lowercase, before → after | 11.3% → 0.9% | 5.8% → 0.2% |
| Flagged (under 80% of words kept or length changed by more than 15%) | 7 | 0 |
