# Paper selection

Quick depth: at most 2 candidates, then up to 2 more if neither passes. Candidates 1 and 2 failed the gate, so candidates 3 and 4 were checked. Candidate 4 passed and is the chosen paper. No paper was named or offered by the professor. Search route: OpenAlex works for author A5024712028 (open access, 2021 onward), then the arXiv PDFs. The arXiv export API returned HTTP 403 and Zenodo returned HTTP 403 on 2026-12-02.

Feasibility gate: authorship, access, artifact (pip code), data (public, de-identified), compute fit (CPU-only Apple laptop, free tools, primary experiment plus a clean rerun under about 30 minutes), scale (the effect still shows at the scale run here).

## Candidate 1: Characterizing Students' LLM Usage Behaviors and Their Association with Learning in Critical Thinking Tasks

- Venue and year: EDM 2026 (arXiv comment field), arXiv 2605.04534
- Authors: Minju Park, Ivan Orozco Vasquez, Cristina Conati (last author)
- Open access: https://arxiv.org/abs/2605.04534
- Code: none found in the paper. Data: course data from two offerings of a UBC course; the paper says "All collected data were anonymized prior to analysis" but gives no release link. The Zenodo record 10.5281/zenodo.21040149 is typed as a conference paper (OpenAlex), and Zenodo was not reachable (HTTP 403) to check further.
- Gate: authorship pass; access pass; artifact fail (no code); data fail (no public release found).
- Substance scores: not scored (failed the gate).

## Candidate 2: gaze-relevance: perceived text relevance from eye movements on short and long documents

- Venue and year: Zenodo software record, 2026, 10.5281/zenodo.23103751
- Authors (OpenAlex): Abdulrahman Mohamed Selim, Omair Shahzad Bhatti (DFKI), Cristina Conati (UBC), Michael Barz, Daniel Sonntag (DFKI)
- Open access: https://doi.org/10.5281/zenodo.23103751
- Code and license: could not be read. Zenodo returned HTTP 403 on 2026-12-02 and OpenAlex lists no license. No matching paper or GitHub repository was found in the time box.
- Gate: authorship unverified beyond OpenAlex metadata; access fail (record unreachable); artifact and license unverified, so fail.
- Substance scores: not scored (failed the gate).

## Candidate 3: Evaluating the overall sensitivity of saliency-based explanation methods

- Venue and year: arXiv 2306.13682, 2023
- Authors: Harshinee Sriram, Cristina Conati (both The University of British Columbia, per the PDF byline)
- Open access: https://arxiv.org/abs/2306.13682
- Code: no repository link in the PDF. The experiments explain deep image models (the reference list cites ResNet and MobileNetV2).
- Gate: authorship pass; access pass; artifact fail (no released pip code); compute fit uncertain (deep-model training or inference for saliency maps on CPU).
- Substance scores: not scored (failed the gate).

## Candidate 4: Does Difficulty even Matter? Investigating Difficulty Adjustment and Practice Behavior in an Open-Ended Learning Task

- Venue and year: LAK 2024 (per OpenAlex), arXiv 2311.01934v1 (3 Nov 2023)
- Authors: Anan Schutt, Tobias Huber, Jauwairia Nasir (University of Augsburg), Cristina Conati (University of British Columbia, fourth of five authors), Elisabeth Andre (University of Augsburg). Affiliations taken from the PDF byline.
- Open access: https://arxiv.org/abs/2311.01934
- Code: https://github.com/hcmlab/does-difficulty-matter at commit da6fac3f7bde3f630ea386dd634e46acf707f30b (3 Nov 2023). Python with a pip requirements.txt (scikit-learn, scipy, pandas, pingouin, kneed, efficient-apriori). License: the repository has no LICENSE file, so the code stays in private/ and the mechanism is reimplemented for any public file.
- Data: released in the same repository (data/answer_unfiltered.csv, 1,638 rows; data/questionnaire_unfiltered.csv; data/click_times.csv; data/4pl_thetas_unfiltered.json). Participants carry pseudonymous ids such as "self-det:1"; no names or Prolific ids. The questionnaire file holds age, gender, education, field and a free-text comment. No data license is stated.
- Ethics check: released, de-identified data only; no new participants; no attempt at re-identification. Public outputs will report cluster-level and condition-level statistics only, never per-participant demographics or the free-text comments, and the raw files stay in private/.
- Gate: authorship pass; access pass; artifact pass with the no-license condition above; data pass (public, pseudonymous); compute fit pass (k-means on 4 features for 86 participants, Kruskal-Wallis tests and Apriori rules; seconds on a CPU, estimated, not yet run); scale pass (the full released dataset runs as is, no downscaling needed).
- Substance scores: scientific value 20/30 (a behavior-clustering result on 75 clustered participants that informs adaptive intervention design); centrality 18/25 (user-adaptive learning environments are central to the professor's work, though she is not the lead author); headroom 15/20 (clear checks: cluster stability across seeds and k, the outlier filter, multiple-testing exposure); scale invariance 15/15 (runs at full published scale); application and fit 8/10 (small scikit-learn and statistics pipeline, matches the speed-first rule). Total 76/100.

## Chosen paper

Chosen paper: Candidate 4, "Does Difficulty even Matter? Investigating Difficulty Adjustment and Practice Behavior in an Open-Ended Learning Task" (arXiv 2311.01934v1). It won because it was the only one of the 4 candidates with released code and data: candidates 1 to 3 have no released code, and candidate 2 could not be reached. Its primary result (k-means practice-behavior clusters that differ in normalized learning gain, KW H(4) = 18.43, p = 0.0010) runs on the released CSVs with pip packages on a CPU.
