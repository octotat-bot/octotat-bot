<div align="center">

<a href="https://portfolio-website-five-bice-59.vercel.app"><img src="./cards/hero.svg" width="100%" alt="Mukund Mangla"/></a>
<br/>
<a href="https://portfolio-website-five-bice-59.vercel.app"><img src="./cards/contact-1.svg" width="24%" alt="Portfolio"/></a>
<a href="https://www.linkedin.com/in/mukund-mangla/"><img src="./cards/contact-2.svg" width="24%" alt="LinkedIn"/></a>
<a href="mailto:manglamukund123@gmail.com"><img src="./cards/contact-3.svg" width="24%" alt="Email"/></a>
<a href="https://leetcode.com/u/Hakka123/"><img src="./cards/contact-4.svg" width="24%" alt="LeetCode"/></a>
<br/>
<img src="./cards/heatmap.svg" width="100%" alt="Contribution graph"/>
<br/>
<img src="./cards/activity.svg" width="100%" alt="Monthly contributions and streaks"/>
<br/>
<a href="https://github.com/octotat-bot"><img src="./cards/tile-1.svg" width="32.5%" alt="ACTIVE DAYS"/></a>
<a href="https://github.com/octotat-bot"><img src="./cards/tile-2.svg" width="32.5%" alt="LONGEST STREAK"/></a>
<a href="https://github.com/octotat-bot?tab=repositories"><img src="./cards/tile-3.svg" width="32.5%" alt="PUBLIC REPOS"/></a>
<br/>
<a href="https://github.com/octotat-bot/RepoMind"><img src="./cards/repo-1.svg" width="49%" alt="RepoMind"/></a>
<a href="https://github.com/octotat-bot/Marginalia"><img src="./cards/repo-2.svg" width="49%" alt="Marginalia"/></a>
<a href="https://github.com/octotat-bot/aml-dl-project"><img src="./cards/repo-3.svg" width="49%" alt="aml-dl-project"/></a>
<a href="https://github.com/octotat-bot/DreamSignal"><img src="./cards/repo-4.svg" width="49%" alt="DreamSignal"/></a>
<a href="https://github.com/octotat-bot/smart-resume-analyzer"><img src="./cards/repo-5.svg" width="49%" alt="smart-resume-analyzer"/></a>
<a href="https://github.com/octotat-bot/Ops-Pilot"><img src="./cards/repo-6.svg" width="49%" alt="Ops-Pilot"/></a>
<br/>
<img src="./cards/building.svg" width="100%" alt="Now building"/>

</div>

<sub>Cards are drawn by <code>scripts/render_readme_cards.py</code> and refreshed daily by a GitHub Action. Last refresh: 06 Dec 2026.</sub>
<details>
<summary>Engineering evidence and internship details</summary>

| Project | One engineering decision you can inspect |
| --- | --- |
| RepoMind | The reranker gives a second file a chance when one file dominates vector search. [Retrieval regression tests](https://github.com/octotat-bot/RepoMind/blob/main/backend/tests/test_retrieval_quality.py) |
| Marginalia | The project records 16/16 sample questions passing, including refusals where a passage matches the wording but lacks the answer. [Questions and expected refusals](https://github.com/octotat-bot/Marginalia/blob/main/scripts/evaluate.py) |
| Water Quality Prediction | Trees, neural networks and a hybrid use the same ten station splits. On probe readings alone, Random Forest had the lowest mean absolute error among the individual models compared. [Paired results](https://github.com/octotat-bot/aml-dl-project/blob/main/docs/phase2_conclusions.md) |
| DreamSignal | A late subscriber to the event stream gets the current state, even when transcription and analysis have already finished. [Event-stream tests](https://github.com/octotat-bot/DreamSignal/blob/main/backend/tests/streamDreamEvents.test.js) |
| Smart Resume Analyzer | 336 backend tests pass with 98% line coverage. On 12 synthetic resumes, four scored one band above the reviewer’s label. [Backend tests](https://github.com/octotat-bot/smart-resume-analyzer/tree/main/backend/tests) · [Per-resume results](https://github.com/octotat-bot/smart-resume-analyzer/blob/main/docs/evaluation.md) |
| OpsPilot | Each request carries a snapshot of its approval workflow so later template edits preserve the route already in progress. [Approval transitions](https://github.com/octotat-bot/Ops-Pilot/blob/main/backend/src/controllers/approvalController.js) |

### Mindenious · AI/ML Intern

**July 2026 · Remote**

I built **Marginalia** so a reader can ask a question about a PDF and check the answer against the original page. I kept page numbers with each indexed passage and added refusal checks for questions the document leaves open.

[Try the sample PDF](https://github.com/octotat-bot/Marginalia#try-a-question-with-a-known-source) · [Inspect the evaluation questions](https://github.com/octotat-bot/Marginalia/blob/main/scripts/evaluate.py)

### SkillOrbit · AI Intern

**August 2026 · Remote**

I built **Smart Resume Analyzer** to show how a resume earns its score for a target role. Six weighted criteria determine the score. Optional AI feedback suggests edits after scoring. I checked the rules against 12 synthetic resumes and documented the four cases that scored one band above the reviewer’s label.

[Explore the analyzer](https://github.com/octotat-bot/smart-resume-analyzer) · [Read the per-resume results](https://github.com/octotat-bot/smart-resume-analyzer/blob/main/docs/evaluation.md)

</details>

<details>
<summary>More repositories</summary>


- [Grief Companion](https://github.com/octotat-bot/grief-companion): helps people write difficult messages
- [Ember](https://github.com/octotat-bot/ember): real-time restaurant operations
- [Balancio](https://github.com/octotat-bot/balancio): shared expenses with real-time sync
- [HabitFlow](https://github.com/octotat-bot/habitflow): habit tracking with mood analytics
- [PlaceNext](https://github.com/octotat-bot/PlaceNext): campus placement management
- [TrailBoard](https://github.com/octotat-bot/TrailBoard) uses a separate Yjs value for each note field so moving a note and editing it can happen concurrently.

</details>


[Live contribution calendar](https://github.com/users/octotat-bot/contributions) · [Daily refresh](https://github.com/octotat-bot/octotat-bot/actions/workflows/profile-cards.yml) · [Card source and preview instructions](PROFILE_CARDS.md)

