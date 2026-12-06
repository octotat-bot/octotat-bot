<a href="#selected-work">
  <picture>
    <source media="(max-width: 650px)" srcset="cards/hero-compact.svg">
    <img src="cards/hero.svg" width="100%" alt="Mukund Mangla — Full-stack and AI/ML engineering. Web Development Intern at LogicVeda.">
  </picture>
</a>

<p>
  <a href="https://mukund-mangla.vercel.app/"><img src="assets/contact-portfolio.svg" width="140" height="44" alt="Portfolio"></a>
  <a href="https://www.linkedin.com/in/mukund-mangla/"><img src="assets/contact-linkedin.svg" width="140" height="44" alt="LinkedIn"></a>
  <a href="mailto:manglamukund123@gmail.com"><img src="assets/contact-email.svg" width="140" height="44" alt="Email"></a>
  <a href="https://leetcode.com/u/Hakka123/"><img src="assets/contact-leetcode.svg" width="140" height="44" alt="LeetCode"></a>
</p>

Computer Science &amp; AI student at Newton School of Technology (class of 2028). I build full-stack applications, retrieval systems and native mobile products.

<p align="center">
  <a href="https://github.com/octotat-bot/Ops-Pilot"><img src="cards/full-stack.svg" width="32.5%" alt="Full-stack engineering: approval workflows and APIs"></a>
  <a href="https://github.com/octotat-bot/RepoMind"><img src="cards/ai-ml.svg" width="32.5%" alt="AI and ML: retrieval systems and model evaluation"></a>
  <a href="https://repetiteapp.github.io/repetite-app/"><img src="cards/product.svg" width="32.5%" alt="Product engineering: native iOS and SwiftUI"></a>
</p>

## Engineering activity

<a href="https://github.com/users/octotat-bot/contributions"><img src="cards/activity.svg" width="100%" alt="Public GitHub contributions: monthly totals, active days, streak and contribution calendar."></a>

[View the live GitHub contribution calendar](https://github.com/users/octotat-bot/contributions) · [Dashboard refresh](https://github.com/octotat-bot/octotat-bot/actions/workflows/profile-cards.yml)

## Internships

### LogicVeda · Web Development Intern

**December 2026 – Present**


### Mindenious · AI/ML Intern

**July 2026 · Remote**

I built **Marginalia** so a reader can ask a question about a PDF and check the answer against the original page. I kept page numbers with each indexed passage and added refusal checks for questions the document leaves open.

<a href="https://github.com/octotat-bot/Marginalia#try-a-question-with-a-known-source"><img src="assets/internship-marginalia.svg" width="640" alt="Marginalia sample: a question about remote work leads to a cited answer on page 12 of the employee policy."></a>

[Try the sample PDF](https://github.com/octotat-bot/Marginalia#try-a-question-with-a-known-source) · [Inspect the evaluation questions](https://github.com/octotat-bot/Marginalia/blob/main/scripts/evaluate.py)

### SkillOrbit · AI Intern

**August 2026 · Remote**

I built **Smart Resume Analyzer** to show how a resume earns its score for a target role. Six weighted criteria determine the score. Optional AI feedback suggests edits after scoring. I checked the rules against 12 synthetic resumes and documented the four cases that scored one band above the reviewer’s label.

<a href="https://github.com/octotat-bot/smart-resume-analyzer/blob/main/docs/evaluation.md"><img src="assets/internship-resume.svg" width="640" alt="One evaluation case: a web developer resume labelled Good by the reviewer scored 90 out of 100, in the Excellent band."></a>

[Explore the analyzer](https://github.com/octotat-bot/smart-resume-analyzer) · [Read the per-resume results](https://github.com/octotat-bot/smart-resume-analyzer/blob/main/docs/evaluation.md)

## Selected work

<p align="center">
  <a href="https://github.com/octotat-bot/RepoMind"><img src="assets/repomind.svg" width="49%" alt="RepoMind locates source code and cites file and line ranges."></a>
  <a href="https://github.com/octotat-bot/Marginalia"><img src="assets/marginalia.svg" width="49%" alt="Marginalia answers PDF questions with page citations."></a>
  <a href="https://github.com/octotat-bot/aml-dl-project"><img src="assets/water.svg" width="49%" alt="Water Quality Prediction compares models on held-out river stations."></a>
  <a href="https://github.com/octotat-bot/DreamSignal"><img src="assets/dreamsignal.svg" width="49%" alt="DreamSignal transcribes voice entries and streams processing updates."></a>
  <a href="https://github.com/octotat-bot/smart-resume-analyzer"><img src="assets/resume.svg" width="49%" alt="Smart Resume Analyzer scores resumes using explicit rules."></a>
  <a href="https://github.com/octotat-bot/Ops-Pilot"><img src="assets/ops-pilot.svg" width="49%" alt="OpsPilot routes requests through assigned approval stages."></a>
</p>

| Project | One engineering decision you can inspect |
| --- | --- |
| RepoMind | The reranker gives a second file a chance when one file dominates vector search. [Retrieval regression tests](https://github.com/octotat-bot/RepoMind/blob/main/backend/tests/test_retrieval_quality.py) |
| Marginalia | The project records 16/16 sample questions passing, including refusals where a passage matches the wording but lacks the answer. [Questions and expected refusals](https://github.com/octotat-bot/Marginalia/blob/main/scripts/evaluate.py) |
| Water Quality Prediction | Trees, neural networks and a hybrid use the same ten station splits. On probe readings alone, Random Forest had the lowest mean absolute error among the individual models compared. [Paired results](https://github.com/octotat-bot/aml-dl-project/blob/main/docs/phase2_conclusions.md) |
| DreamSignal | A late subscriber to the event stream gets the current state, even when transcription and analysis have already finished. [Event-stream tests](https://github.com/octotat-bot/DreamSignal/blob/main/backend/tests/streamDreamEvents.test.js) |
| Smart Resume Analyzer | 336 backend tests pass with 98% line coverage. On 12 synthetic resumes, four scored one band above the reviewer’s label. [Backend tests](https://github.com/octotat-bot/smart-resume-analyzer/tree/main/backend/tests) · [Per-resume results](https://github.com/octotat-bot/smart-resume-analyzer/blob/main/docs/evaluation.md) |
| OpsPilot | Each request carries a snapshot of its approval workflow so later template edits preserve the route already in progress. [Approval transitions](https://github.com/octotat-bot/Ops-Pilot/blob/main/backend/src/controllers/approvalController.js) |

## Building now

**Repetite** brings workout and food logs into one native iOS app. I use SwiftUI for the interface, SwiftData for storage and HealthKit to connect health data. [Explore Repetite](https://repetiteapp.github.io/repetite-app/)

<p align="center">
  <a href="https://repetiteapp.github.io/repetite-app/"><img src="https://raw.githubusercontent.com/repetiteapp/repetite-app/main/images/today-dark.webp" width="24%" alt="Repetite Today screen"></a>
  <a href="https://repetiteapp.github.io/repetite-app/"><img src="https://raw.githubusercontent.com/repetiteapp/repetite-app/main/images/train-dark.webp" width="24%" alt="Repetite workout screen"></a>
  <a href="https://repetiteapp.github.io/repetite-app/"><img src="https://raw.githubusercontent.com/repetiteapp/repetite-app/main/images/food-dark.webp" width="24%" alt="Repetite food screen"></a>
  <a href="https://repetiteapp.github.io/repetite-app/"><img src="https://raw.githubusercontent.com/repetiteapp/repetite-app/main/images/coach-dark.webp" width="24%" alt="Repetite AI coach screen"></a>
</p>

## More projects

<img src="assets/map.svg" width="100%" alt="Transit map of projects. LLM and retrieval line: Grief Companion, Smart Resume Analyzer, Marginalia, RepoMind, DreamSignal, Repetite. Full stack line: HabitFlow, PlaceNext, Balancio, Ember, Trailboard, DreamSignal. Machine learning line: Water quality, DreamSignal.">

<details>
<summary>Explore the repositories</summary>


- [Grief Companion](https://github.com/octotat-bot/grief-companion): helps people write difficult messages
- [Ember](https://github.com/octotat-bot/ember): real-time restaurant operations
- [Balancio](https://github.com/octotat-bot/balancio): shared expenses with real-time sync
- [HabitFlow](https://github.com/octotat-bot/habitflow): habit tracking with mood analytics
- [PlaceNext](https://github.com/octotat-bot/PlaceNext): campus placement management
- [TrailBoard](https://github.com/octotat-bot/TrailBoard) uses a separate Yjs value for each note field so moving a note and editing it can happen concurrently.

</details>
