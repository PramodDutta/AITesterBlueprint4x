# AI Tester Blueprint 4x

A practical field guide for QA engineers building and testing systems that use language models.

Start with a login story. What can you assert from its acceptance criteria? Which earlier test already covers it? If an agent opens a browser and says it passed, what would convince you? Those questions connect the prompt templates, Jira workflows, retrieval systems, browser agents and evaluations in this repository.

<a id="chapters"></a>
<a id="chapter-directory"></a>

## Contents

| Part | Chapters |
|---|---|
| **I · From requirements to useful artifacts** | [01 · LLM Basics](#chapter-01-llm-basics) · [02 · Prompt Engineering](#chapter-02-prompt-engineering) · [03 · Local Test Case Generator](#chapter-03-local-test-case-generator) · [04 · JobKit AI](#chapter-04-jobkit-ai) · [05 · Job Tracker AI](#chapter-05-job-tracker-ai) · [06 · Branding and LinkedIn Skills](#chapter-06-branding-and-linkedin-skills) |
| **II · Workflow automation** | [07 · AI Agents](#chapter-07-ai-agents) · [08 · n8n Agents](#chapter-08-n8n-agents) · [09 · LangFlow](#chapter-09-langflow) |
| **III · Retrieval and tool access** | [10 · RAG Basics](#chapter-10-rag-basics) · [11 · RAG Implementation](#chapter-11-rag-implementation) · [12 · QABuddy, Hybrid RAG for QA](#chapter-12-qabuddy-hybrid-rag-for-qa) · [13 · MCP Basics](#chapter-13-mcp-basics) · [14 · MCP Servers by Vibe Coding](#chapter-14-mcp-servers-by-vibe-coding) |
| **IV · Python and browser agents** | [15 · Python and PyTest](#chapter-15-python-and-pytest) · [16 · AI Agents with CrewAI](#chapter-16-ai-agents-with-crewai) · [17 · AI Agents with LangChain](#chapter-17-ai-agents-with-langchain) |
| **V · Evaluation and next steps** | [18 · Why Evaluate LLMs?](#chapter-18-why-evaluate-llms) · [19 · DeepEval Basics](#chapter-19-deepeval-basics) · [20 · DeepEval Framework](#chapter-20-deepeval-framework) · [21 · AI Agents with LangGraph](#chapter-21-ai-agents-with-langgraph) |

[How to use the book](#how-to-use-the-book) · [Glossary](#glossary) · [Supporting projects and field notes](#supporting-projects-and-field-notes) · [License](#license)

<a id="overview"></a>

## How to use the book

Read the illustrated lesson in each chapter, try the question or exercise, then open its lab notes for code, diagrams and setup. Paths in links start at the repository root. Run shell commands from the directory named in the example.

| If you want to… | Start here | What you can check |
|---|---|---|
| Do a first exercise without accounts | [Python comparisons](#chapter-15-python-and-pytest), then [DeepEval Exact Match](#chapter-19-deepeval-basics) | Predict an output, run it, and inspect a failing assertion or score. |
| Build from an issue tracker | [Ticket readiness](#chapter-07-ai-agents), then [n8n](#chapter-08-n8n-agents) or [Langflow](#chapter-09-langflow) | Follow an issue key from the input through to the evidence in the result. |
| Investigate an unsupported answer | [RAG Explorer](#chapter-10-rag-basics), then [QABuddy](#chapter-12-qabuddy-hybrid-rag-for-qa) | Inspect the retrieved passages before changing the generation prompt. |
| Evaluate an assistant someone else built | [LLM evaluation](#chapter-18-why-evaluate-llms), then [the chatbot and voice exercises](#evaluate-a-model-a-chatbot-and-a-voice-agent) | Score an observed reply against independently supplied context. |
| Trace a browser test step by step | [LangGraph and Playwright](#chapter-21-ai-agents-with-langgraph) | Follow a login check through Chromium, then run a suite three times and see which tests are [flaky](#project-find-the-flaky-tests). |

**Choose the environment for the exercise.** The root Python project uses Python 3.13 or newer and `uv`. Chapters 19 and 21 each have their own Python 3.12 environment and lockfile. Streamlit applications list their dependencies in their chapter, Java examples use Maven, and the front ends have their own Node manifests. A fixture, a recorded demo and a live provider call have different setup requirements. Each chapter identifies the path it uses. [Root project](pyproject.toml) · [DeepEval setup](chapter_19_DeepEval_Basics/install.md) · [LangGraph setup](chapter_21_AI_Agent_LangGraph/setup.md)

**First experiment.** From the root, run this with Python 3. The script asks for three integers and prints `12`. Repeat it with a tie for the maximum. Before reading the implementation, write down one example that would distinguish comparing numbers from comparing strings. [Exercise 46](chapter_15_Python_PyTest/ex_06_Conditions/46.py)

```sh
printf '10\n12\n11\n' | python3 chapter_15_Python_PyTest/ex_06_Conditions/46.py
```

## Part I · From requirements to useful artifacts

Begin with a login requirement. Decide what the evidence supports, specify the output you need, then carry those habits into a test generator, a résumé, a job tracker and a writing skill.

### Chapter 01: LLM Basics

![A question is checked against available evidence and missing observations.](docs/book/images/chapter-01.webp)

A tester asks a model to write cases for a login form. It returns a plausible case that locks the account after three attempts. Where did *three* come from? A language model can continue a familiar pattern even when the requirement gives no number. That makes the expected result impossible to defend in a review.

Give the model a short requirement such as “An invalid password displays an error.” Ask for its verified facts, unknowns, proposed test and self-check. You can justify attempting an invalid password and observing an error. The exact message, retry limit and lockout duration remain open questions. That separation is the first skill this book builds on. [Chapter 01 verification rules](chapter_01_LLM_BASICS/ANTI-HALLUCINATION.rules.md)

**Try it on paper.** Add “after three consecutive failures” to the requirement. Identify which assertion you can now write and which details still need an answer.

### Chapter 02: Prompt Engineering

![A login requirement becomes a structured prompt and test cases.](docs/book/images/chapter-02.webp)

“Write Selenium code for a Salesforce login” leaves the model to choose the language, structure and success condition. RICE-POT makes those decisions reviewable. Its seven fields are role, instructions, context, expected result, parameters, output and tone. Fill in the expected result before choosing the output format. A neatly formatted script can still assert the wrong behavior. [Original task](chapter_02_Prompt_Eng/00_Task1.md) · [Prompt template](chapter_02_Prompt_Eng/01_RICE_POT_Template.md)

**Follow one requirement into code.** Compare the valid and invalid login tests. Find the action shared by both in the page object, then find the different observation each test makes. For a different job, such as reviewing a Jira story, choose a skill from the catalog by the artifact you want back. [Selenium example](chapter_02_Prompt_Eng/RICE_POT_SeleniumAdvanceFramework/) · [54-skill catalog](chapter_02_Prompt_Eng/prompt_templates/README.md)

<details>
<summary>Prompt suite, skill catalog and installation</summary>

RICE-POT template framework for structured prompt engineering, a Salesforce Selenium test
framework built with the Page Object Model pattern, and a
[54-skill QA prompt suite](chapter_02_Prompt_Eng/prompt_templates/README.md).

#### The 54-skill QA prompt suite

Every skill is a folder holding a `SKILL.md` with YAML frontmatter, so it drops straight into
`~/.claude/skills/` or `~/.codex/skills/` and is invoked by name. 36 skills come from
[skillmasterclass](https://github.com/PramodDutta/skillmasterclass/tree/d8c5108d5ae524b10a5a1c695cdee8cfc018be7b/skillmasterclass/skills)
and are hardened here for credential handling, execution authorization, network isolation, and
evidence redaction. 18 are new: API testing, AI safety and guardrails, and test deliverables.

```mermaid
flowchart LR
    S["QA Prompt Skill Suite<br/>54 skills"]

    S --> U["36 upstream<br/>hardened here"]
    S --> N["18 new<br/>in this repo"]

    U --> A["stlc/ · 14"]
    U --> B["playwright/ · 11"]
    U --> C["selenium/ · 11"]
    N --> D["api_testing/ · 6"]
    N --> E["safety_guardrails/ · 6"]
    N --> F["test_deliverables/ · 6"]

    classDef root fill:#57606a,stroke:#24292f,color:#fff
    classDef core fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef ext fill:#2da44e,stroke:#0f5323,color:#fff
    class S,U,N root
    class A,B,C core
    class D,E,F ext
```

Where each group plugs into the lifecycle:

```mermaid
flowchart LR
    P1["01<br/>Requirement<br/>Analysis"] --> P2["02<br/>Test<br/>Planning"] --> P3["03<br/>Test<br/>Design"] --> P4["04<br/>Test Case<br/>Development"] --> P5["05<br/>Test<br/>Execution"] --> P6["06<br/>Defect<br/>Management"] --> P7["07<br/>Test<br/>Closure"] --> GATE{{"Human<br/>review gate"}}

    P3 -.-> API["api_testing/<br/>6 skills"]
    P3 -.-> SAFE["safety_guardrails/<br/>6 skills"]
    P4 -.-> PW["playwright/<br/>11 skills"]
    P4 -.-> SE["selenium/<br/>11 skills"]
    API -.-> P5
    PW -.-> P5
    SE -.-> P5
    SAFE -.-> P6
    P7 -.-> DEL["test_deliverables/<br/>6 skills"]
    DEL -.-> GATE

    classDef core fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef pack fill:#8250df,stroke:#4a1f8f,color:#fff
    classDef ext fill:#2da44e,stroke:#0f5323,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    class P1,P2,P3,P4,P5,P6,P7 core
    class PW,SE pack
    class API,SAFE,DEL ext
    class GATE gate
```

Nothing in the suite is self-approving. Skills report only what the supplied evidence supports,
mark anything unverified as unknown rather than assuming it passed, and stop at a human review
gate before a plan, case set, defect, report, or release decision counts as final.

<details>
<summary><b>STLC · 14 skills</b>: requirement analysis through test closure</summary>

| Skill | What it does |
| --- | --- |
| `jira-requirement-analyzer` | Score a JIRA ticket against a readiness checklist, return gaps, ambiguities, risks, and clarifying questions |
| `test-plan-generator` | Fetch a ticket and fill the standard test plan template, stopping for human review |
| `test-scenario-designer` | Derive positive, negative, boundary, and cross-role scenarios traced to each acceptance criterion |
| `api-test-designer` | Map endpoint or contract coverage across happy path, schema, auth, negative, boundary, and idempotency |
| `test-case-writer` | Expand approved scenarios into preconditions, ordered steps, expected results, and required data |
| `test-data-generator` | Produce labeled valid, invalid, boundary, and synthetic data sets per field or scenario |
| `automation-script-generator` | Framework-neutral handoff for an approved case, plus a Playwright versus Selenium stack decision |
| `test-execution-tracker` | Record pass, fail, blocked, or not-run per case with evidence, then roll up cycle progress |
| `regression-suite-selector` | Map a change to the tests that exercise it and rank a risk-based run set |
| `bug-reporter` | Turn an observed failure into a structured, reproducible defect report |
| `bug-triage-assistant` | Group likely duplicates, propose severity and priority, and route a defect backlog |
| `rca-analyzer` | Run 5-Whys plus fishbone to separate root cause from symptom and propose corrective actions |
| `test-coverage-analyzer` | Build a traceability view and surface untested ACs, thin areas, and orphan tests |
| `test-closure-reporter` | Roll cycle metrics into highlights, risks, and an advisory go or no-go |

</details>

<details>
<summary><b>Playwright · 11 skills</b>: TypeScript automation pack</summary>

| Skill | What it does |
| --- | --- |
| `pw-test-generator` | Generate a TypeScript spec from an approved, detailed test case |
| `pw-page-object-builder` | Build a POM class with `getByRole` / `getByTestId` locators, action methods, and a static `PATH` |
| `pw-locator-fixer` | Rewrite brittle XPath, CSS class, and nth-child selectors into resilient ones with a before and after map |
| `pw-fixture-designer` | Design typed auth, seeded-data, and page-object fixtures with correct scope and teardown |
| `pw-network-mocker` | Stub responses and error states via `page.route` to remove backend flakiness |
| `pw-api-tester` | Cover an endpoint through the request context: happy path, schema, auth, negative, boundary |
| `pw-visual-regression` | Set up `toHaveScreenshot` with masking, thresholds, and a baseline strategy |
| `pw-accessibility-auditor` | Wire `@axe-core/playwright` checks and triage violations against a supplied policy |
| `pw-trace-analyzer` | Read a `trace.zip` timeline to isolate the failing action and recommend the fix |
| `pw-flaky-debugger` | Root-cause races, hard waits, and shared state, then propose deterministic fixes |
| `pw-ci-configurator` | Generate a GitHub Actions workflow with sharding, blob and HTML reports, and artifacts |

</details>

<details>
<summary><b>Selenium · 11 skills</b>: Java, TestNG, Maven automation pack</summary>

| Skill | What it does |
| --- | --- |
| `se-test-generator` | Generate a Selenium 4 plus TestNG Java test from an approved case using explicit waits |
| `se-page-object-builder` | Build a Java POM class with `@FindBy` or explicit locators plus `WebDriverWait` |
| `se-locator-strategist` | Replace brittle absolute XPath with `By.id`, CSS, or Selenium 4 relative locators |
| `se-wait-fixer` | Remove `Thread.sleep` and implicit-explicit wait mixing in favor of `WebDriverWait` or `FluentWait` |
| `se-driver-manager` | Set up Selenium Manager or WebDriverManager with browser options and a thread-safe factory |
| `se-framework-scaffolder` | Scaffold a Maven plus TestNG project: base test, POM package, config loader, logging, reporting |
| `se-data-driven-designer` | Design `@DataProvider` or Excel, CSV, JSON driven tests across valid, invalid, and boundary sets |
| `se-cross-browser-runner` | Parameterize Chrome, Firefox, and Edge execution via `testng.xml` or a factory |
| `se-grid-configurator` | Configure Selenium Grid 4 hub and node or Docker, and wire `RemoteWebDriver` for parallel runs |
| `se-report-integrator` | Integrate Allure or ExtentReports with listeners, screenshot on failure, and step logging |
| `se-flaky-debugger` | Diagnose `StaleElementReferenceException` and timing races, plus a finite rerun plan |

</details>

<details>
<summary><b>API testing · 6 skills</b>: new in this repo</summary>

| Skill | What it does |
| --- | --- |
| `api-contract-validator` | Compare observed requests and responses with an OpenAPI contract and report drift |
| `api-collection-builder` | Turn approved cases into a runnable Postman/Newman or Bruno collection |
| `api-workflow-tester` | Design stateful multi-call flows across lifecycles, async jobs, events, and callbacks |
| `api-authorization-boundary-tester` | Build a policy-backed access matrix for BOLA and IDOR, tenant isolation, and privilege boundaries |
| `api-resilience-tester` | Plan bounded fault tests for timeouts, retries, 429 throttling, duplicates, and recovery |
| `api-performance-test-planner` | Draft workloads, thresholds, and abort conditions with an optional k6 or JMeter skeleton |

</details>

<details>
<summary><b>AI safety and guardrails · 6 skills</b>: new in this repo</summary>

| Skill | What it does |
| --- | --- |
| `ai-threat-modeler` | Map assets, trust boundaries, memory, retrieval, tools, abuse cases, and residual risk |
| `prompt-injection-resilience-tester` | Cover direct and indirect injection, instruction hierarchy, obfuscation, and canary exfiltration |
| `sensitive-data-leakage-tester` | Probe prompts, context, retrieval, caches, logs, and retention with synthetic canaries |
| `ai-agent-tool-safety-tester` | Verify tool allowlists, least privilege, approval gates, dry runs, idempotency, and rollback |
| `content-safety-guardrail-evaluator` | Measure unsafe acceptance, appropriate refusal, over-refusal, and multi-turn policy coverage |
| `ai-fairness-bias-evaluator` | Run subgroup, paired counterfactual, and intersectional fairness tests on synthetic or consented data |

</details>

<details>
<summary><b>Test deliverables · 6 skills</b>: new in this repo</summary>

| Skill | What it does |
| --- | --- |
| `review-test-deliverables` | Quality-check a QA artifact and return source-located findings before peer review |
| `maintain-test-traceability` | Maintain a versioned RTM from requirements through cases, runs, defects, and evidence |
| `draft-test-status-brief` | Draft an as-of daily or weekly QA status from approved execution and risk snapshots |
| `assemble-release-decision-record` | Map evidence to exit criteria and record the gate decision, waivers, and conditions |
| `curate-test-evidence-bundle` | Inventory, hash, and version existing evidence into a shareable manifest |
| `prepare-qa-audit-handoff` | Index deliverables against an audit control list with custodians and chain of custody |

</details>

#### Install a skill

```bash
skill_source=chapter_02_Prompt_Eng/prompt_templates/api_testing/api-contract-validator
skill_destination="$HOME/.codex/skills/api-contract-validator"

if [ -e "$skill_destination" ]; then
  echo "Skill already exists; compare and back it up before an explicitly approved update."
  exit 1
fi

mkdir -p "$(dirname "$skill_destination")"
cp -R "$skill_source" "$skill_destination"
```

Then invoke it by name, such as `$api-contract-validator`. The 18 new skills also ship an
`agents/openai.yaml` so Codex picks up their metadata.

</details>

### Chapter 03: Local Test Case Generator

![A Jira issue goes through the generator to produce test case rows.](docs/book/images/chapter-03.webp)

The input to the Streamlit app is a **Jira key**. The app fetches the ticket, combines its description and acceptance criteria, fills a template and asks for a table with six columns. This gives you two places to investigate a bad case. Was the requirement missing when the prompt was assembled, or did the model add something unsupported after receiving it? [App and prompt assembly](chapter_03_Local_TC_Generator/src/app.py) · [Generation template](chapter_03_Local_TC_Generator/templates/testcase_creator.md)

**Trace one row.** Pick its expected result and point to the ticket sentence that supports it. Then inspect the provider selection. A run configured to try Ollama first can fall back to Groq, so the provider used matters when comparing two outputs. [LLM client](chapter_03_Local_TC_Generator/src/llm_client.py)

<details>
<summary>Streamlit implementation, settings and data flow</summary>

A two-screen Streamlit application that generates test cases from Jira tickets using a local LLM with cloud fallback.

#### Features

- Chat-style interface: type a Jira ticket key and get structured test cases
- Fetches ticket details (summary, description, acceptance criteria) from Jira REST API
- Generates test cases using Ollama (`gemma3:1b` on `localhost:11434`) by default
- Automatic fallback to Groq cloud API when Ollama is unavailable
- Settings page to configure Jira credentials, LLM provider, and Groq API key
- Credentials persisted via `.env` (seed) and `config.json` (runtime store)
- Anti-hallucination prompt template with strict formatting rules

#### File structure

```
chapter_03_Local_TC_Generator/
├── src/
│   ├── app.py                 # Main Streamlit chat screen
│   ├── pages/
│   │   └── settings.py        # Settings screen (Jira + LLM config)
│   ├── config_store.py        # Settings persistence (.env -> config.json)
│   ├── jira_client.py         # Jira REST API wrapper
│   ├── llm_client.py          # Ollama + Groq orchestrator with fallback
│   ├── requirements.txt       # Python dependencies
│   ├── Finetune_Prompt.md     # Original design prompt
│   ├── Prompt.md              # Project requirements
│   ├── plan.md                # Implementation plan
│   ├── .env                   # Credentials (git-ignored)
│   └── config.json            # Runtime settings (git-ignored)
└── templates/
    └── testcase_creator.md    # Test case generation template
```

#### Running the app

```bash
cd chapter_03_Local_TC_Generator/src
pip install -r requirements.txt
streamlit run app.py
```

#### Environment variables

Seed these in `chapter_03_Local_TC_Generator/src/.env`, which is git-ignored:

```
JIRA_URL=https://your-org.atlassian.net
JIRA_EMAIL=you@example.com
JIRA_API_TOKEN=your-jira-api-token
GROQ_API_KEY=your-groq-api-key
OLLAMA_MODEL=gemma3:1b
```

#### Data flow

```
User types "create test cases for JIRA-102"
  -> app.py parses JIRA-102 via regex
  -> jira_client.py fetches ticket from Jira REST API
  -> templates/testcase_creator.md loaded and merged with ticket content
  -> llm_client.py tries Ollama first, falls back to Groq
  -> Test cases rendered as a formatted markdown table in chat
```

</details>

### Chapter 04: JobKit AI

![A job description and existing experience inform a tailored résumé.](docs/book/images/chapter-04.webp)

A job description describes what an employer wants. A résumé is a claim about work someone has actually done. This exercise puts a structured specification between the two. The writer can change the order of existing evidence, flag an unverified claim, and render a Word document after review. That intermediate file makes the editorial decisions inspectable. [Tailoring skill and writing rules](chapter_04_JobKitAI/resume-helper/resume-tailor/)

**Compare the two outputs.** Open the Accenture and Mouser specifications beside the rendered résumés. Pick one skill emphasized for a particular role. Which part of the candidate's history supports it, and how did its placement change? [Structured specifications](chapter_04_JobKitAI/output/.specs/) · [Word examples](chapter_04_JobKitAI/output/)

<details>
<summary>Résumé specifications and rendering</summary>

A resume tailoring toolkit that turns raw LinkedIn job exports into tailored,
per-role resumes. The `resume-tailor` skill reads a job description, produces a
structured spec (`.specs/*.json`) with highlighted skills, fit-gap notes, and
section-by-section content, then renders a polished `.docx` into `output/`.

**Q&A - why use this?**
- **Q: When do I reach for it?** A: When applying to a specific role and you want the resume keywords, ordering, and emphasis matched to that posting instead of sending one generic CV.
- **Q: What does it replace?** A: Manual copy-paste tailoring in Word, and the guesswork of which buzzwords a posting actually screens for.
- **Q: What's the gotcha?** A: The spec flags fit gaps (missing years, unverified claims) rather than papering over them. Resolve every `[confirm ...]` marker before sending anything out.

```mermaid
flowchart LR
    CSV["linkedin_jobs.csv<br/>LinkedIn export"] --> JD["Pick a job<br/>description"]
    JD --> SKILL["resume-tailor<br/>skill"]
    SKILL --> SPEC[".specs/job.json<br/>structured spec +<br/>fit gaps"]
    SPEC --> REVIEW{"Human<br/>review"}
    REVIEW --> DOCX["output/*.docx<br/>tailored resume"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class CSV,JD src
    class SKILL,SPEC ai
    class REVIEW gate
    class DOCX out
```

The repo ships two worked examples: specs and rendered docx files for an
Accenture Test Automation Lead and a Mouser Electronics Software QA Team Lead.

</details>

### Chapter 05: Job Tracker AI

![An application card moves on a board backed by IndexedDB.](docs/book/images/chapter-05.webp)

After tailoring a résumé, track what happened to the application. Here the interesting behavior is persistence. Moving a card updates its status in a browser database. The card's identifier ties the record before the move to the one you see after a reload. [Board implementation](chapter_05_JobTrackerAI/src/App.jsx) · [IndexedDB storage](chapter_05_JobTrackerAI/src/db.js)

**Try a state transition.** Create a fictional application, move it to another column and reload the same browser profile. Look for one card with the new status. That single check exercises the UI, the write operation and the next read. The storage module also shows why an import replaces records inside a transaction.

<details>
<summary>Data model, state transitions and setup</summary>

A local-first kanban board for tracking job applications. Six columns from
Wishlist to Rejected, drag-and-drop between stages, all data stored in the
browser's IndexedDB so nothing leaves the machine.

#### Features

- Kanban board with six status columns: Wishlist, Applied, Follow-up, Interview, Offer, Rejected
- Drag-and-drop between columns via dnd-kit, with pointer and keyboard sensors
- Add/edit modal with company, role, LinkedIn URL, resume used, salary range, date applied, status, and notes
- Resume name autocomplete from previously used resumes
- Search by company or role, sort by newest or oldest applied date
- Header metrics: total jobs, interviews, offers
- JSON backup export and import (import replaces existing data after confirmation)
- Light/dark theme toggle persisted in localStorage
- Delete confirmation dialog, toast notifications, Escape-to-close modals

#### Tech stack

| Layer | Choice |
| --- | --- |
| UI | React 18 + Vite |
| Styling | Tailwind CSS 3 (`darkMode: 'class'`) |
| Drag and drop | @dnd-kit/core + @dnd-kit/sortable |
| Persistence | IndexedDB via `idb` |
| Icons | lucide-react |

#### Data model

Each job is one record in the `jobs` object store of the `job-tracker-ai`
IndexedDB database, keyed by `id`, indexed by `status` and `dateApplied`:

```js
{
  id: 'uuid',
  company: 'Accenture',
  role: 'Test Automation Lead',
  linkedInUrl: 'https://linkedin.com/jobs/...',
  resumeUsed: 'QA_Lead_Resume',
  dateApplied: '2026-08-23',
  salaryRange: '',
  notes: '',
  status: 'applied',   // wishlist | applied | follow-up | interview | offer | rejected
  createdAt: '...',
  updatedAt: '...',
}
```

#### Running the app

```bash
cd chapter_05_JobTrackerAI
npm install
npm run dev        # http://localhost:5173
```

#### State flow

```mermaid
flowchart LR
    LOAD["Mount<br/>getAllJobs()"] --> BOARD["Kanban board<br/>grouped by status"]
    BOARD -->|"drag card"| DND["handleDragEnd<br/>saveJob(updated)"]
    BOARD -->|"add / edit"| MODAL["JobModal<br/>validated form"]
    MODAL --> SAVE["saveJob()"]
    BOARD -->|"delete"| CONFIRM["ConfirmDelete"] --> DEL["removeJob()"]
    BOARD --> EXPORT["Export JSON backup"]
    EXPORT -.-> IMPORT["Import replaces<br/>all jobs"] --> REPLACE["replaceAllJobs()"]
    DND --> BOARD
    SAVE --> BOARD
    DEL --> BOARD
    REPLACE --> BOARD

    classDef ui fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef store fill:#8250df,stroke:#4a1f8f,color:#fff
    classDef io fill:#2da44e,stroke:#0f5323,color:#fff
    class LOAD,BOARD,MODAL,CONFIRM ui
    class DND,SAVE,DEL,REPLACE store
    class EXPORT,IMPORT io
```

**Q&A - why use this?**
- **Q: When do I reach for it?** A: Any active job hunt where you are juggling more than a handful of applications across stages.
- **Q: What does it replace?** A: The spreadsheet. Status changes become a drag instead of a cell edit, and search plus metrics come free.
- **Q: What's the gotcha?** A: Data lives only in that browser's IndexedDB. Use Export before clearing site data or switching machines; import replaces everything.

</details>

### Chapter 06: Branding and LinkedIn Skills

![A source idea becomes an article, a post and two image briefs.](docs/book/images/chapter-06.webp)

A reusable writing skill has a testable contract. Here one seed produces four deliverables for two audiences. A long article has room for a worked example, while a LinkedIn post needs to make the same point in a shorter space. The two image briefs describe what an illustrator should show. [Chapter guide](chapter_06_Branding_LinkedinSkills/README.md)

**Review a pack.** Start with the seed in the worked example. Trace one factual claim through the article and the post. Check each output against the deliverable specifications, including the image briefs. This is the same distinction you used in Chapter 02 between satisfying a requested format and preserving the meaning of the input. [Worked example](chapter_06_Branding_LinkedinSkills/content-repurpose-pack/references/worked-example.md) · [Deliverable specifications](chapter_06_Branding_LinkedinSkills/content-repurpose-pack/references/deliverable-specs.md)

<details>
<summary>Content formats, voice guide and hook examples</summary>

A Claude/Codex skill that turns any content seed into a publish-ready pack in
The Testing Academy voice. Drop in a title, rough bullets, a screenshot, a URL,
a thread, or a spoken dump. The skill returns a Medium article, a LinkedIn post,
LinkedIn image prompts, and a Medium cover prompt.

The voice spec, deliverable formats, and a full worked example live in
[chapter_06_Branding_LinkedinSkills/README.md](chapter_06_Branding_LinkedinSkills/README.md).

#### What it produces

| File | Job |
| --- | --- |
| `pack-1-medium-article.md` | 2,500 to 3,200 word Medium draft |
| `pack-2-linkedin-post.md` | Hook ladder, 220 to 260 word post, first-comment blocks |
| `pack-3-linkedin-image-prompts.md` | Style C v2 tweet-screenshot cards |
| `pack-4-medium-image-prompt.md` | Style A 16:9 cyber infographic cover |

```mermaid
flowchart LR
    subgraph IN["Seed"]
        T["Title"]
        B["Bullets"]
        U["URL"]
        D["Dump"]
    end

    SKILL["content-repurpose-pack"]

    subgraph OUT["Pack"]
        P1["Medium<br/>article"]
        P2["LinkedIn<br/>post"]
        P3["LinkedIn<br/>cards"]
        P4["Medium<br/>cover"]
    end

    T --> SKILL
    B --> SKILL
    U --> SKILL
    D --> SKILL
    SKILL --> P1 --> PUB{"Human<br/>publish"}
    SKILL --> P2 --> PUB
    SKILL --> P3 --> PUB
    SKILL --> P4 --> PUB

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    class T,B,U,D src
    class SKILL ai
    class P1,P2,P3,P4 out
    class PUB gate
```

#### File structure

```
chapter_06_Branding_LinkedinSkills/
├── files.zip                         # original archive
├── content-repurpose-pack.skill      # packaged bundle
└── content-repurpose-pack/
    ├── SKILL.md                      # pipeline and hook protocol
    └── references/
        ├── brand-voice.md            # Hook / Story / Offer, 13 threads
        ├── deliverable-specs.md      # exact formats for the four files
        └── worked-example.md         # one full input-to-output pass
```

#### Install the skill

```bash
skill_source=chapter_06_Branding_LinkedinSkills/content-repurpose-pack
skill_destination="$HOME/.claude/skills/content-repurpose-pack"

if [ -e "$skill_destination" ]; then
  echo "Skill already exists; compare and back it up before an explicitly approved update."
  exit 1
fi

mkdir -p "$(dirname "$skill_destination")"
cp -R "$skill_source" "$skill_destination"
```

For Codex, use `$HOME/.codex/skills/content-repurpose-pack`. Then invoke it by
name, such as `$content-repurpose-pack`.

#### Pack pipeline

```mermaid
flowchart LR
    SEED["Any seed<br/>title, bullets,<br/>URL, dump"] --> SHAPE["Identify shape<br/>reconcile the<br/>promised number"]
    SHAPE --> MINE["Mine five things<br/>thesis, framework,<br/>assets, numbers"]
    MINE --> VOICE["Map to voice<br/>Hook / Story / Offer"]
    VOICE --> PACK["Four pack files"]
    PACK --> SWEEP["Grep sweep<br/>chai, BFSI, sprint tests"]
    SWEEP --> PUBLISH{"Human<br/>publish"}

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class SEED src
    class SHAPE,MINE,VOICE,SWEEP ai
    class PACK out
    class PUBLISH gate
```

#### Voice spine

Same three beats on LinkedIn and Medium. Only the word budget changes. The usual
miss is a great Hook and Story with no Offer.

```mermaid
flowchart LR
    HOOK["HOOK<br/>earn the expand"] --> STORY["STORY<br/>one real receipt"]
    STORY --> OFFER["OFFER<br/>so what do I do"]

    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef pack fill:#8250df,stroke:#4a1f8f,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class HOOK ai
    class STORY pack
    class OFFER out
```

```mermaid
flowchart TB
    L1["Hook: 2 lines"] --> L2["Receipt with an undeniable detail"]
    L2 --> L3["Two-beat punch, under 8 words"]
    L3 --> L4["Steelman, then pivot"]
    L4 --> L5["X is not Y. X is Z."]
    L5 --> L6["One-tier offer"]
    L6 --> L7["Hashtags"]

    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef pack fill:#8250df,stroke:#4a1f8f,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class L1,L2 ai
    class L3,L4,L5 pack
    class L6,L7 out
```

Offer rotation: four posts on a belief or a question, then one free asset, and a
product link only for real launches.

```mermaid
flowchart LR
    T1["Tier 1<br/>Belief"] --> T2["Tier 2<br/>Question"]
    T2 --> T3["Tier 3<br/>Asset"]
    T3 --> T4["Tier 4<br/>Product"]

    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef pack fill:#8250df,stroke:#4a1f8f,color:#fff
    class T1,T2 out
    class T3 ai
    class T4 pack
```

#### Hook ladder

When the ask is controversial, the skill returns three labelled variants instead
of sanitizing or refusing.

```mermaid
flowchart TB
    ASK["Controversial hooks requested"] --> A["A. Prediction<br/>forecast, not fake data"]
    ASK --> B["B. Threat<br/>highest reach"]
    ASK --> C["C. Receipt<br/>a story, not a claim"]

    A --> LI["LinkedIn: A or C"]
    C --> LI
    B --> X["X: B often belongs here"]
    C --> REC["Default on LinkedIn"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    classDef pack fill:#8250df,stroke:#4a1f8f,color:#fff
    class ASK src
    class A ai
    class B gate
    class C,REC out
    class LI,X pack
```

**Q&A - why use this?**
- **Q: When do I reach for it?** A: When a seed needs to become a Medium + LinkedIn + image pack in this voice, not a generic rewrite.
- **Q: What does it replace?** A: Re-prompting from scratch for length, banned phrases, first-comment splits, and image specs.
- **Q: What's the gotcha?** A: A pack with no receipt is the biggest quality drop. Supply a real story, or accept a composite flagged for anonymization. No em dashes, anywhere.

</details>

[Back to contents](#contents)

## Part II · Workflow automation

The next three projects all use tickets. Compare who chooses the next step, where a model call occurs and which step reads or writes to an external system.

### Chapter 07: AI Agents

![Ticket readiness leads to either a plan or questions for the author.](docs/book/images/chapter-07.webp)

Before asking a model for a formal plan, decide whether there is enough evidence to plan from. The two synthetic tickets make that decision visible. BOOK-214 includes acceptance criteria and rich Jira content. BOOK-999 has a short description and no acceptance criteria. A useful outcome for the second ticket is a list of gaps the author can fill. [Fixture descriptions](chapter_07_AI_Agents/Test-Plan-Agent-Blast/fixtures/README.md)

**Trace the decision.** Follow the normalized ticket through readiness, plan generation and rendering. The model supplies structured plan content. Python owns the checks and rendering, which lets the fixture tests exercise both paths offline. From the project folder, run `python tests/test_pipeline.py`. [Pipeline and setup](chapter_07_AI_Agents/Test-Plan-Agent-Blast/README.md) · [Offline checks](chapter_07_AI_Agents/Test-Plan-Agent-Blast/tests/test_pipeline.py)

<details>
<summary>Architecture, readiness gates and CLI</summary>

A **Test Plan Agent**: give it a Jira ID, get back a formal 14-section test plan
where every claim traces to a real field on the ticket. Built with the
**B.L.A.S.T.** protocol on the **A.N.T.** 3-layer architecture.

**Why:** the naive version (paste a ticket into a chat window, ask for a test plan)
hallucinates acceptance criteria, produces a different shape every run, and gives you
no way to tell which step went wrong when the output is bad.

**Q&A - why use this?**
- **Q: When do I reach for it?** A: When a story needs a review-ready test plan and you need every scope decision defensible to a reviewer.
- **Q: What does it replace?** A: Hand-writing the same 14 sections per ticket, and the re-prompting loop when a chat model drifts from your template.
- **Q: What's the gotcha?** A: It will refuse a thin ticket rather than invent one, returning a gap report instead. That is the design, not a bug: 2 of 4 real tickets were refused in testing.

#### The B.L.A.S.T. protocol

Five phases with hard gates. Nothing enters `tools/` until Discovery Questions are
answered, the data schema is frozen, and the blueprint is approved.

```mermaid
flowchart LR
    P0["Protocol 0<br/>Initialize memory"] --> GATE{{"Gates A/B/C<br/>halt until green"}}
    GATE --> B["B - Blueprint<br/>5 discovery questions<br/>freeze the schema"]
    B --> L["L - Link<br/>prove every connection<br/>before any logic"]
    L --> A["A - Architect<br/>SOPs first, then tools"]
    A --> S["S - Stylize<br/>frozen template<br/>output gates"]
    S --> T["T - Trigger<br/>UI + CLI"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class P0 src
    class GATE gate
    class B,L,A ai
    class S,T out
```

Four memory files carry the project state: `task_plan.md` (phases and checklists),
`findings.md` (research and constraints), `progress.md` (a timestamped log of what was
done, what errored, what the result was), and `LLM.md` (the constitution: schemas,
18 behavioural rules, 10 architectural invariants).

#### A.N.T. 3-layer architecture

The premise: **LLMs are probabilistic, business logic must be deterministic.** So the
pipeline is seven steps and exactly one of them calls a model.

```mermaid
flowchart TB
    subgraph L1["Layer 1 - Architecture (architecture/)"]
        SOP["6 markdown SOPs<br/>Golden Rule: SOP changes before code"]
    end
    subgraph L2["Layer 2 - Navigation (navigation.py)"]
        NAV["Routes tools, owns failure branches<br/>parses intent with a regex, not an LLM"]
    end
    subgraph L3["Layer 3 - Tools (tools/)"]
        T1["jira_fetch · field_map<br/>adf_flatten · normalize"]
        T2["readiness · render · trace<br/>6 of 9 are pure functions"]
        T3["plan_build<br/>THE ONLY probabilistic step"]
    end

    SOP --> NAV --> T1 --> T2
    NAV --> T3

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class SOP src
    class NAV ai
    class T1,T2 out
    class T3 gate
```

The pipeline, end to end:

```mermaid
flowchart LR
    P["prompt<br/>'plan SOAP-1'"] --> K["parse key<br/>regex"]
    K --> F["fetch<br/>REST v3"]
    F --> N["normalize<br/>ADF to markdown"]
    N --> R{{"readiness<br/>score >= 5/11?"}}
    R -->|no| GAP["gap report<br/>NO plan written"]
    R -->|yes| LLM["one LLM call<br/>returns JSON"]
    LLM --> V{{"schema gate<br/>2 retries max"}}
    V --> RND["render<br/>frozen template"]
    RND --> MD["plan.md + trace.json"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class P,K,F,N src
    class LLM ai
    class R,V gate
    class RND,MD,GAP out
```

#### Running the agent

```bash
cd chapter_07_AI_Agents/Test-Plan-Agent-Blast
pip install -r requirements.txt
cp .env.example .env          # or use the Settings page
streamlit run app.py          # UI on :8501
```

Open **Settings** first: add the Jira URL, email and API token plus an LLM key
(DeepSeek or Groq, both OpenAI-compatible), then press both **Test connection**
buttons. The CLI mirrors the UI:

```bash
python run.py SOAP-1                    # generate a plan
python run.py "make a plan for VWO-49"  # natural language, same result
python run.py --health                  # prove both connections
python run.py --dry-run SOAP-1          # fetch + normalize, no LLM call
```

Exit codes: `0` ok, `2` bad input, `3` auth, `4` not found, `5` rate limited,
`6` schema violation, `7` LLM failure.

#### Anti-hallucination design

The model returns **JSON, not markdown**. `render.py` owns the format, so the model
never sees the template and cannot drift from it. Two schema fields do the real work:

```json
{
  "scope": [{
    "type": "Error Handling",
    "rationale": "Assert the 400 response names the offending field.",
    "justified_by": "FR-03: the system must reject requests missing sISBN."
  }],
  "assumptions": [{
    "field": "environment.url",
    "assumed_value": "QA environment (URL not specified in ticket)",
    "why": "Ticket does not provide a concrete environment URL"
  }]
}
```

`justified_by` is required on every scope entry and must name the ticket fact that put
it there. A model that cannot fill it has just admitted the entry is padding, and the
schema rejects the response. That turns "please do not hallucinate" from a hopeful
instruction into a structural constraint. Anything filled without ticket evidence lands
in `assumptions[]` and renders into the deliverable, not into a debug log.

#### Field notes from the build

Three findings that only surfaced by running it against a live Jira and a live model:

| Finding | Why it matters |
|---|---|
| **Jira answers 404, not 401**, on `/issue/{key}` when auth is bad | It hides issue existence from unauthenticated callers, so an expired token presents as a *missing ticket*. The fix is to call `/myself` on a 404 to disambiguate. |
| **Groq counts `max_tokens` against the TPM limit** | The reservation is billed, not the completion. A 2,669-token prompt with `max_tokens: 8000` reads as 10,669 against an 8,000 cap. Check the reservation before slimming the payload. |
| **`config.json` silently shadowed `.env`** | Saving credentials in the UI wrote them to `config.json`, which outranks `.env`, so later edits to `.env` were ignored with no indication. Settings now shows the source of every value. |

</details>

### Chapter 08: n8n Agents

![An automation workflow turns screenshot evidence into a Jira issue.](docs/book/images/chapter-08.webp)

Read an n8n workflow from its trigger to its last observable action. In the Jira pair, fetching a ticket and creating one look similar on the canvas, but the second operation writes a record. Later flows add triage, a spreadsheet, root-cause reporting, social content and approval. An arrow tells you where data goes. Opening the node tells you what that step can do with it. [Nine workflow exports](chapter_08_n8n/Agents/) · [n8n workflow documentation](https://docs.n8n.io/workflows/)

**Walk through the screenshot reporter.** Follow an uploaded image from the browser to the webhook, through report drafting, into the Jira attachment, then back to the UI. Identify the first node that changes Jira and the field that lets the UI open the resulting issue. The standalone front end lives at the repository root. [UI request and response contract](ui_screenshotbugAIAgent/README.md)

<details>
<summary>All nine workflows, prompts and the screenshot UI</summary>

Nine n8n workflows plus the prompt files that drive them. The chapter walks the same
Jira-agent idea from chapter 07 across a visual low-code canvas, then pushes past it
into multi-tool agents (Jira + Google Sheets), local models, a deterministic RCA
pipeline, a LinkedIn content chain, a scheduled poster that stops for human approval
before it publishes, a screenshot-to-bug-report intake, and a custom React UI
(`ui_screenshotbugAIAgent/`) deployed on Vercel that wraps workflow 09 behind a
branded, paste-friendly front end.

**Why:** an agent loop drawn on a canvas is legible to people who will not read a call
stack. It also makes the failure modes visible: you can see exactly where the LLM is
allowed to decide, and where a plain node does the work.

```
chapter_08_n8n/
├── 01_Raw_BugTriage.prompt.md        # the persona-only triage prompt (v1)
├── 02_ModifiedBugTriagePrompt.prompt.md  # v2: same persona + tool-calling contract
├── 03_RCA_AI_Agent.prompt.md         # the meta-prompt that generated workflow 05
├── Agents/
│   ├── 01_FetchJIRATicket_AIAgent.json   # 9 nodes: chat/schedule -> agent -> Jira get
│   ├── 02_CreateJIRATicket_AIAgent.json  # 9 nodes: same shape, Jira create
│   ├── 03_FetchJIRACreateTCAIAgent_Local_LLM_ollama.json  # 6 nodes: local Ollama / Groq brain
│   ├── 04_BugTriageAIAgent.json          # 12 nodes: Jira + Google Sheets, two tools
│   ├── 05_RCA_Chatgpt_Jira_Production_Bug_RCA_Automation.json  # 35 nodes: full RCA pipeline
│   ├── 06_Social_Media_AIAgent.json      # 15 nodes: topic -> post -> image -> review -> LinkedIn
│   ├── 07_Social_Post_Generator (Gemini+ Upload Post).json  # 14 nodes: scheduled post + Telegram approval
│   ├── 08_Screenshot_To_Bug_Reporter_AIAgent.json  # 11 nodes: screenshot -> vision -> Jira bug
│   ├── 09_Screenshot_To_Bug_Reporter_AIAgent_UI.json  # webhook variant for the custom UI
│   ├── Plan.md                       # model research + design notes for 08
│   ├── Prompt.md                     # the build prompt that produced 08 and 09
│   └── screenshot-bug-reporter-live-run.png  # a real run: VWO-125 filed from a login error
└── resources/
    ├── Jira_Bug_Triage_Sample.xlsx   # the triage sheet the agent writes into
    └── VWO-49_RCA.doc                # a sample RCA output
```

Import any file through **n8n > Workflows > Import from File**, then attach your own
credentials. n8n stores credentials by reference, so the exported JSON carries no secrets.
Workflow 07 is the one exception worth knowing about: it calls the Gemini image endpoint
through a raw HTTP Request node, so the key travels in a plain header parameter rather
than a credential. That value ships as the placeholder `YOUR_GEMINI_API_KEY`. Replace it
on import, or better, move it into a Header Auth credential (see the Q&A under 07).

#### The Jira agent pair (01, 02)

The starting shape: a trigger, a brain, a memory, and exactly one Jira tool. A chat
message like "fetch PROJ-12" or "raise a bug for the login page" becomes a real Jira
API call.

```mermaid
flowchart LR
    CT["Chat trigger"] --> AG["AI Agent"]
    ST["Schedule trigger"] --> AG
    BR["Brain<br/>OpenAI chat model"] --> AG
    ME["Memory<br/>buffer window"] --> AG
    AG --> JT["Jira tool<br/>get / create issue"]
    JT --> OUT["Issue fetched<br/>or created"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class CT,ST src
    class AG,BR ai
    class ME,JT gate
    class OUT out
```

**Q&A - why use this?**
- **Q: When do I reach for it?** A: When the workflow should be editable by someone who does not write Python, or when it needs to run on a schedule without hosting your own app.
- **Q: What does it replace?** A: The glue code around auth, retries and scheduling.
- **Q: What's the gotcha?** A: The agent decides *when* to call the Jira tool, so a vague prompt can create the wrong ticket. Chapter 07's approach (deterministic fetch, one bounded LLM step) trades that flexibility for repeatability.

#### Swapping the brain: local Ollama and Groq (03)

The same fetch agent with the OpenAI node replaced. Two model nodes sit in the file:
an **Ollama Chat Model** (wired in, runs on your own machine) and a **Groq Chat Model**
(parked, swap the connection to use it). Memory is dropped, so the run is stateless.

```mermaid
flowchart LR
    CT["Chat trigger"] --> AG["AI Agent"]
    OL["Ollama Chat Model<br/>local, wired in"] --> AG
    GQ["Groq Chat Model<br/>hosted, parked"] -.swap.-> AG
    AG --> JT["Jira tool<br/>get an issue"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef alt fill:#8250df,stroke:#4c2889,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    class CT src
    class AG,OL ai
    class GQ alt
    class JT gate
```

**Q&A - why use this?**
- **Q: Why bother running locally?** A: Ticket text is company data. A local model keeps it on your machine, and the token bill goes to zero.
- **Q: What breaks?** A: Small local models are weaker at tool calling. They will describe the Jira call instead of making it. Groq is the middle ground: hosted and fast, but still not OpenAI-grade at multi-step tool use.
- **Q: How do I decide?** A: Start on a hosted model to prove the workflow, then downgrade the brain and see if the tool calls survive.

#### Bug triage into Google Sheets (04)

The first genuinely multi-tool agent: it reads **many** Jira issues, triages each one,
and writes a row per issue into a Google Sheet keyed on `jira_key`. Four brains are
present in the file (OpenAI wired in, Groq and DeepSeek parked) so you can A/B the
triage quality on the same prompt.

```mermaid
flowchart LR
    CT["Chat trigger"] --> AG["AI Agent"]
    BR["Brain<br/>OpenAI / Groq / DeepSeek"] --> AG
    ME["Memory<br/>buffer window"] --> AG
    AG --> JT["Jira tool<br/>get many issues"]
    AG --> GS["Google Sheets tool<br/>append or update row"]
    JT --> LOOP["Triage issue 1 -> write<br/>triage issue 2 -> write"]
    LOOP --> GS
    GS --> OUT["Triage sheet<br/>keyed on jira_key"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class CT src
    class AG,BR ai
    class ME,JT,GS,LOOP gate
    class OUT out
```

The two prompt files next to it are the interesting part, because they are the same
prompt one revision apart:

| | `01_Raw_BugTriage.prompt.md` | `02_ModifiedBugTriagePrompt.prompt.md` |
|---|---|---|
| Length | 72 lines | 370 lines |
| Covers | Persona, severity vs priority, S0-S4 and P0-P4 scales, category taxonomy, triage checklist, rules of the desk | All of that, **plus** the tool contract |
| Missing | Any mention of the tools | - |
| Adds | - | Mandatory execution order, pagination and dedup rules, per-issue write loop, column-by-column sheet mapping, sheet-tool error handling, final summary format |

Version 1 produces excellent triage *as text*. It does not reliably call Google Sheets,
because nothing in it says the agent must. Version 2 keeps the judgment intact and bolts
on the execution contract: retrieve, triage one, **write one**, repeat, and never invent
a Jira issue.

**Q&A - why use this?**
- **Q: What is the actual lesson?** A: A great persona prompt is not an agent prompt. The moment tools enter, you have to spell out the call order, the loop granularity, and what counts as success.
- **Q: Why write one row at a time?** A: Batching at the end means one failure loses the whole run. Per-issue writes make a partial run still useful.
- **Q: Why is `jira_key` the match column?** A: It makes the write idempotent. Re-running updates rows instead of duplicating them.

#### Production bug RCA pipeline (05)

The largest workflow in the repo: 35 nodes that turn a Jira production-bug event into a
formatted RCA workbook in Google Drive, as both a Google Sheet and an `.xlsx` export.

The architectural rule is the opposite of workflow 04. Jira, Drive and Sheets are **not**
agent tools here. They are plain deterministic nodes. The AI Agent does exactly one job:
turn the evidence package into structured RCA JSON, validated by an output parser.

```mermaid
flowchart TD
    JT["Jira trigger<br/>production bug"] --> CFG["Workflow Configuration"]
    MT["Manual trigger + sample event"] --> CFG
    CFG --> NRM["Normalize Jira event"]
    NRM --> GET["Jira: get issue + comments"]
    GET --> JQL["Verify production JQL"]
    JQL --> ISP{"Still a production bug?"}
    ISP -->|no| SK1["Skip: JQL no longer matches"]
    ISP -->|yes| AUD["Audit: read rows"]
    AUD --> DUP{"Duplicate revision?"}
    DUP -->|yes| SK2["Skip: already generated"]
    DUP -->|no| EV["Build Jira evidence package"]
    EV --> AI["AI Agent: generate RCA<br/>structured output parser"]
    AI --> VAL{"RCA JSON valid?"}
    VAL -->|no| ERR["Stop and error"]
    VAL -->|yes| WB{"Existing workbook?"}
    WB -->|yes| REUSE["Reuse workbook"]
    WB -->|no| COPY["Drive: copy RCA template"]
    REUSE --> POP["Sheets: clear + populate"]
    COPY --> POP
    POP --> XLSX["Drive: export + name + move .xlsx"]
    XLSX --> LOG["Audit: append success"]
    LOG --> SUM["Success summary"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    classDef bad fill:#cf222e,stroke:#82071e,color:#fff
    class JT,MT,CFG,NRM,GET src
    class AI ai
    class JQL,ISP,DUP,VAL,WB,EV,AUD gate
    class COPY,REUSE,POP,XLSX,LOG,SUM out
    class SK1,SK2,ERR bad
```

Three guards run before a single token is spent: the JQL re-check (the label may have
been removed since the trigger fired), the audit-table dedup (same issue, same revision,
already done), and the structured-output validation (a malformed RCA stops the run
instead of writing garbage into the template).

`03_RCA_AI_Agent.prompt.md` is the 1019-line meta-prompt that produced this workflow. It
specifies the config Set node, the template requirement, every node in the required
workflow, the RCA agent system prompt, the structured output schema, the human review
rule, and the acceptance tests. The workflow JSON is the output; the prompt is the spec.

**Q&A - why use this?**
- **Q: Why not let the agent call Jira and Sheets itself, like workflow 04?** A: Because an RCA writes into a shared template that people sign off on. You do not want the model deciding whether to copy a file. Agentic where judgment is needed, deterministic everywhere else.
- **Q: What does the audit table buy me?** A: Idempotency. Jira fires on every update; without the audit row you would generate a fresh RCA workbook on every comment.
- **Q: Why copy a template instead of building the sheet?** A: The template carries formatting, formulas, dropdowns and named worksheets. Copying preserves all of it; generating from scratch loses it.

#### Social media content chain (06)

Two independent pipelines in one file, both on schedule triggers. The main chain is a
sequence of specialised agents rather than one agent with many tools:

```mermaid
flowchart LR
    ST["Schedule trigger"] --> TG["Content Topic Generator"]
    TG --> CC["Content Creator<br/>LinkedIn post"]
    CC --> IMG["Gemini: generate image"]
    CC --> HT["HashTags agent"]
    IMG --> MG["Merge"]
    HT --> MG
    MG --> RV["Review the Post"]
    RV --> LI["LinkedIn: create a post"]

    ST2["Schedule trigger 2"] --> CG["Content Generator<br/>Gemini tool + memory"]
    CG --> LI2["LinkedIn: create a post"]
    CG --> UP["Upload Post node"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class ST,ST2 src
    class TG,CC,HT,RV,CG,IMG ai
    class MG gate
    class LI,LI2,UP out
```

**Q&A - why use this?**
- **Q: Why five agents instead of one?** A: Each one has a single job and a short prompt, so you can read its output and fix the one that is wrong. A single mega-agent asked to pick a topic, write, illustrate, tag and review will quietly do the last step badly.
- **Q: What is the Review node for?** A: It is the quality gate before anything reaches a real audience. Swap it for a manual approval node if you are not ready to auto-post.
- **Q: How does this relate to chapter 06?** A: Chapter 06 is the voice and hook system as a Claude skill. This is the same idea running unattended on a schedule.

#### Scheduled post generator with human approval (07)

**Concept:** a fully unattended LinkedIn poster that runs every morning at 10:00, writes
the post, generates its own illustration, and then **stops** and asks a human on Telegram
to approve before anything is published.

**Why:** workflow 06 gates its output with another agent. An LLM reviewing an LLM catches
tone problems but will never catch the one that matters, which is a post you simply did
not want to go out under your name. This chain puts a person in that seat without
re-introducing the manual work of writing.

Two vendors sit in one chain on purpose. Gemini Flash picks the topic (cheap, high volume,
low stakes) and GPT writes the post (the step whose quality you actually feel). The image
comes from the Gemini image endpoint via a raw HTTP Request node, is converted to a binary
PNG, and rides along as the LinkedIn share media.

```mermaid
flowchart LR
    ST["Schedule trigger<br/>daily at 10:00"] --> TG["Content Topic Generator<br/>Gemini Flash + parser"]
    TG --> CC["Content Creator<br/>GPT + parser<br/>title / body / tags / image prompt"]
    CC --> IMG["HTTP Request<br/>Gemini image endpoint"]
    IMG --> CF["Convert to File<br/>base64 -> PNG binary"]
    CF --> TA{"Telegram sendAndWait<br/>human approves?"}
    TA -->|approved| LI["LinkedIn: create post<br/>shareMediaCategory IMAGE"]
    TA -.no reply.-> HOLD["Run waits<br/>nothing is published"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    classDef bad fill:#cf222e,stroke:#82071e,color:#fff
    class ST src
    class TG,CC,IMG ai
    class CF,TA gate
    class LI out
    class HOLD bad
```

The whole gate is one node. `sendAndWait` suspends the execution and resumes it only when
the reply arrives, so no approval means no post rather than a default-yes:

```json
{
  "name": "Send a text message",
  "type": "n8n-nodes-base.telegram",
  "parameters": {
    "operation": "sendAndWait",
    "chatId": "859100842",
    "message": "={{ $('Content Creator (Linkedin Post)').item.json.output.post_body }}"
  }
}
```

```json
{
  "name": "Create a post",
  "type": "n8n-nodes-base.linkedIn",
  "parameters": {
    "text": "={{ $('Content Creator (Linkedin Post)').item.json.output.post_body }}",
    "shareMediaCategory": "IMAGE",
    "additionalFields": {
      "title": "={{ $('Content Creator (Linkedin Post)').item.json.output.post_title }}",
      "visibility": "PUBLIC"
    }
  }
}
```

| | 06: agent review | 07: human approval |
|---|---|---|
| Gate | `Review the Post` agent | Telegram `sendAndWait` |
| Blocks on | Model judgment | A real reply |
| Failure mode | Approves a bad post confidently | Nothing posts until you answer |
| Use when | Volume matters more than any single post | Your name is on it |

**Q&A - why use this?**
- **Q: Why `sendAndWait` instead of a Telegram send plus an IF node?** A: `sendAndWait` parks the execution and resumes on reply. A plain send would fire the message and continue straight into the LinkedIn node, which is exactly the thing the gate exists to prevent.
- **Q: Why does the image go through an HTTP Request node instead of the Gemini node?** A: The image endpoint returns base64 inside a nested `steps[1].content[0].data` path, so the response needs a `Convert to File` step to become the PNG binary LinkedIn wants. That also means the key lives in a header parameter, not a credential. Swap `YOUR_GEMINI_API_KEY` for a **Header Auth** credential (`authentication: genericCredentialType`) if you would rather it never touched the JSON.
- **Q: What's the gotcha?** A: The topic-generator's output parser is set to `manual` with no schema, so the second agent's prompt reads `$json.output.properties.topic.type` and picks up the literal string `"string"` out of the JSON Schema envelope instead of the topic. Fill in the first parser's `inputSchema` (as the second one does) and the expression shortens to `$json.output.topic`. It is a good illustration of the real hazard in visual pipelines: a wrong expression does not crash, it quietly feeds plausible garbage forward.

#### Screenshot to bug reporter (08)

**Concept:** a hosted upload form takes a screenshot plus optional error logs, a vision
model drafts a complete structured bug report from what it can actually see, and the
workflow files it into Jira with the original PNG attached to the ticket.

**Why:** the visual detail is the part testers summarise away. The red banner, the
overlapping div, the truncated error string: all of it is in the screenshot and almost
none of it survives being retyped into a ticket by hand.

This is the first workflow in the chapter with a **human file-upload intake**. Nothing in
01-07 ingests a user-supplied file, and the string `base64` appears nowhere else in the
chapter.

```mermaid
flowchart LR
    FT["Form trigger<br/>screenshot + logs"] --> NI["Normalize intake<br/>resolve binary, build prompts"]
    NI --> B64["Extract from file<br/>binary to base64"]
    B64 --> GV["Groq vision<br/>qwen3.6-27b, JSON mode"]
    GV --> PB["Parse bug report<br/>validate + render description"]
    PB --> JC["Jira: create bug<br/>VWO / Bug"]
    JC --> PA["Prepare attachment<br/>re-attach binary"]
    PA --> JA["Jira: add attachment<br/>screenshot on the ticket"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class FT src
    class GV ai
    class NI,B64,PB,PA gate
    class JC,JA out
```

Note what is **not** here: no AI Agent node. The model gets exactly one bounded job, and
every other step is a plain deterministic node. This is workflow 05's shape, not workflow
01's. An agent node would also hand the tool-calling loop the decision of whether to look
at the image at all.

The whole model call is one HTTP node, and the key never enters the file:

```json
{
  "method": "POST",
  "url": "https://api.groq.com/openai/v1/chat/completions",
  "authentication": "predefinedCredentialType",
  "nodeCredentialType": "groqApi",
  "jsonBody": "={{ JSON.stringify({ model: 'qwen/qwen3.6-27b', response_format: { type: 'json_object' }, messages: [ { role: 'system', content: $('Normalize Intake').first().json.system_prompt }, { role: 'user', content: [ { type: 'text', text: $('Normalize Intake').first().json.user_prompt }, { type: 'image_url', image_url: { url: 'data:' + $('Normalize Intake').first().json.mime_type + ';base64,' + $json.screenshot_b64 } } ] } ] }) }}"
}
```

`Agents/Plan.md` carries the full model research. The short version is that Groq's vision
lineup contracted through 2026: `llama-3.2-11b-vision` was decommissioned and Llama 4
Scout and Maverick left the supported list, so the only image-capable models left are
`qwen/qwen3.6-27b` and `qwen/qwen3.8-27b`, both Preview.

| | Groq `qwen3.6-27b` | OpenRouter `glm-5.3-flash` |
|---|---|---|
| Input / output per M | $0.60 / $3.00 | $0.075 / $0.25 |
| Per bug report | ~$0.0036 | ~$0.0004 |
| Status | Preview | Production |
| JSON | `response_format` honoured | No server-side schema enforcement |
| Pick it for | Speed | Cost, and stability |

**Q&A - why use this?**
- **Q: Why is the binary re-attached twice?** A: Because it does not survive the HTTP hop, and Jira's create response carries none either. Nodes 5 and 7 both pull it back from `$('Normalize Intake').first().binary`. Forgetting this is the single most common way a file-handling n8n workflow silently posts a ticket with no attachment.
- **Q: Why resolve the uploaded file by `Object.keys(item.binary)[0]` instead of by name?** A: The Form Trigger derives the binary property name from the field label, and the exact form has changed between n8n versions. Taking the first key and re-keying it to a stable `screenshot` property means the rest of the workflow depends on our name, not n8n's.
- **Q: What's the gotcha?** A: A vision model asked for a bug report will always produce one. Upload a screenshot of a perfectly healthy page and a careless prompt invents a defect to fill the schema. The system prompt therefore forbids inventing anything not visible and requires a `confidence` field, and that unbroken-page run is the test worth doing first.

#### Screenshot to bug reporter UI (09)

**Concept:** workflow 08 with its Form Trigger swapped for a **Webhook** and a **Respond to
Webhook** node bolted on the end, so a custom front end can call it as a JSON API and get
the filed ticket back instead of an n8n-hosted HTML page.

**Why:** an n8n form is fine for a demo, but the moment you want your own branding, a paste
-from-clipboard upload, or the Jira key rendered back to the reporter, you need a real API
and a real UI in front of it.

The front end lives in [`ui_screenshotbugAIAgent/`](ui_screenshotbugAIAgent/) (Vite + React
+ Tailwind) and is deployed on Vercel. A real run, end to end:

![The UI after filing VWO-125 from a live login error](docs/book/images/lab-08-screenshot-bug-reporter-live-run.webp)

Note what the model read off that screenshot: the exact banner text, the email in the input
(`opg73@singleuseemail.site`), the empty password field, the unchecked reCAPTCHA. That is
the detail a tester would never retype by hand.

```mermaid
flowchart LR
    UI["Vercel UI<br/>paste or drop a screenshot"] --> PX["/api/report<br/>serverless proxy"]
    PX --> WH["n8n Webhook<br/>POST screenshot-bug-report"]
    WH --> NI["Normalize intake"]
    NI --> GV["Groq vision<br/>qwen3.8-27b, JSON mode"]
    GV --> JC["Jira: create + attach"]
    JC --> RW["Respond to Webhook<br/>jira_key, summary, confidence"]
    RW --> UI

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class UI src
    class GV ai
    class PX,WH,NI gate
    class JC,RW out
```

The browser never calls n8n. It posts to a same-origin serverless function, which forwards
the raw multipart body server-side:

```js
// ui_screenshotbugAIAgent/api/report.js
export const config = { api: { bodyParser: false } };  // keep the multipart boundary intact

export default async function handler(req, res) {
  const target = process.env.N8N_WEBHOOK_URL;          // never reaches the browser
  const chunks = [];
  for await (const chunk of req) chunks.push(chunk);

  const upstream = await fetch(target, {
    method: 'POST',
    headers: { 'content-type': req.headers['content-type'] },
    body: Buffer.concat(chunks),
  });
  return res.status(200).json(JSON.parse(await upstream.text()));
}
```

**Q&A - why use this?**
- **Q: Why a proxy instead of calling n8n from the browser?** A: Two reasons. CORS, which a same-origin request sidesteps entirely, and secrecy: a webhook URL in client-side JavaScript is readable in devtools, and anyone who finds it can file tickets into your project.
- **Q: Why does `bodyParser` have to be off?** A: The payload is `multipart/form-data` carrying an image. Parsing and re-serialising it destroys the boundary, and n8n then receives no file. Forward the raw bytes and set `content-type` from the incoming request.
- **Q: How long have I got?** A: The proxy caps at 55s and the Vercel function at 60s. A Groq run plus two Jira calls lands around 6-30s, so it fits, but a cold start on a slow run can crowd it. The UI walks five stage labels on a timer so the wait reads as progress, not a hang.
- **Q: What's the gotcha?** A: The `/form/<uuid>` URL n8n shows you belongs to the **Form Trigger** and serves HTML. Workflow 09 uses a Webhook node, so its address is `/webhook/screenshot-bug-report`. Point the proxy at the form URL and it half-works in the worst way: the bug gets filed, but the reply is an HTML page, so the UI reports a non-JSON response and you never see the key.

#### The failure worth teaching

The first live run submitted a screenshot of a **perfectly healthy page**. The model
returned `"confidence": "high"` and invented a layout defect, claiming the heading was
truncated to "File a bug from a screens". None of it was in the image.

The cause was the prompt, in two places:

| Mistake | Fix |
|---|---|
| The task framing presupposed a bug: "Analyze the screenshot and **draft the bug report**" | Reframed so the **first** instruction is to decide whether a defect exists at all, with "Nothing is wrong here" named as a correct answer |
| The reporter's severity hint (`S4 - cosmetic`) primed it, and it duly found a cosmetic issue | Told explicitly that the severity guess is not evidence, and neither is being asked for a report |

**A generator asked for X will produce X.** If "nothing to report" is a valid outcome, the
prompt has to make it an explicit first-class branch, not a caveat buried in a rule list.
Which is why the negative case, uploading a screenshot of a normal page and expecting low
confidence, is the **first** test to run after any prompt or model change, not the last.

#### Cross-chapter takeaway

Workflows 01-04 and 06 are **agentic**: the model chooses which tool to call. Workflows 05,
07, 08 and 09 are **deterministic with bounded LLM steps**, the same shape as chapter 07's
B.L.A.S.T. agent. The chapter is arranged so you feel the difference: agentic is faster to build and
easier to demo, deterministic is what survives contact with a template your team signs off on.

</details>

### Chapter 09: LangFlow

![A ticket key enters a Langflow graph and comes back as a triage report.](docs/book/images/chapter-09.webp)

A flow can return a convincing triage report even if it fetched the wrong ticket. Read the four numbered exports in order. The first connects chat to Groq. The second applies a triage prompt to chat input. The third fetches a fixed Jira issue. The fourth accepts a ticket key from the UI and inserts it into the request URL. The separate custom-component export is a further example in the same folder. [Flow exports](chapter_09_LangFlow/AIAgents/) · [Langflow flow concepts](https://docs.langflow.org/concepts-flows)

**Check the boundary.** In the fourth example, follow `input_value` from the HTTP request to the ChatInput node. Check the fetched issue key before reading the model's prose. This catches a class of failures that an HTTP 200 alone cannot reveal. [UI integration notes](chapter_09_LangFlow/ui_bugtriage/README.md)

<details>
<summary>Node graphs, HTTP payloads and proxy configuration</summary>

**Concept:** LangFlow is a visual low-code canvas for building AI pipelines, similar to
n8n but purpose-built for LLM workflows. Drag nodes onto a canvas, connect them, and
export a runnable Python pipeline or a JSON file.

**Why:** n8n is general-purpose automation. LangFlow is LLM-native: vector stores,
prompt templates, chains, agents, and retrievers are first-class nodes, not HTTP
workarounds. It is the tool you reach for when the pipeline is mostly AI reasoning
rather than API orchestration.

```mermaid
flowchart LR
    INSTALL["pip install langflow"] --> RUN["langflow run"]
    RUN --> UI["Web UI on :7860"]
    UI --> CANVAS["Drag nodes<br/>connect pipeline"]
    CANVAS --> EXPORT["Export as Python<br/>or JSON"]
    EXPORT --> DEPLOY["Run anywhere<br/>or host as API"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class INSTALL,RUN src
    class UI,CANVAS ai
    class EXPORT,DEPLOY out
```

```bash
# Quick start
mkdir langflow-qa && cd langflow-qa
python3 -m venv venv
source venv/bin/activate
pip install langflow
langflow run          # opens http://localhost:7860
```

**Q&A - why use this?**
- **Q: When do I reach for LangFlow over n8n?** A: When the pipeline is mostly LLM reasoning (chains, RAG, agents) rather than API orchestration. LangFlow's vector-store and retriever nodes are native; n8n's are HTTP calls.
- **Q: What does it replace?** A: Hand-writing LangChain Python scripts and debugging chain wiring in code. The canvas makes the flow visible.
- **Q: What's the gotcha?** A: LangFlow is a development tool, not a production scheduler. For scheduled, unattended runs with approval gates, n8n (chapter 08) is the better fit.

#### The bug triage flows

The four numbered flows introduce chat, prompt-based triage, a fixed Jira request and a UI-driven request in sequence.

| Flow | Ticket source | Callable from a UI? |
|---|---|---|
| `01_LangFlow_Simple_HelloWorld` | none, ChatInput to GroqModel | the hello-world |
| `002_AI4X_002_..._Agent` | ChatInput passed to the triage prompt | chat input |
| `03_AI4X_003_..._Agentic` | **hardcoded** `VWO-49` in the URL | no, input is ignored |
| `004_AI4X_004_..._Via_UI` | **ChatInput** feeds `{issue_key}` into the URL | yes |

Flow 03 has no ChatInput at all, so `input_value` has nowhere to land and every call
returns the same VWO-49 triage. Flow 004 fixes that by routing the chat input into a
Prompt Template that builds the URL:

```
ChatInput ──► Prompt Template  https://<site>.atlassian.net/rest/api/3/issue/{issue_key}
                 └──► APIRequest ──► Parser ──► Prompt Template (triage) ──► DeepSeek ──► ChatOutput
```

#### Calling a flow from your own UI

**Concept:** every LangFlow flow is already an HTTP endpoint at
`POST /api/v1/run/<flow-id>`, so a front end only has to send JSON and render the reply.

**Why:** the LangFlow canvas is a building tool, not something you hand a tester. A
15-line fetch turns the same flow into an app your batch can actually use.

[`chapter_09_LangFlow/ui_bugtriage/`](chapter_09_LangFlow/ui_bugtriage/) is that front
end: React plus `react-markdown`, no CSS framework, a Run button, and the model's markdown
tables rendered properly.

```js
const res = await fetch('/api/run', {            // vite proxy locally, Vercel function in prod
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    output_type: 'chat',
    input_type: 'chat',        // MUST be "chat" - see the gotcha below
    input_value: 'VWO-51',     // the ticket key; there is no "issue_key" field
    session_id: 'ui-1a2b3c',
  }),
});
const data = await res.json();
const text = data.outputs[0].outputs[0].results.message.data.text;
```

```mermaid
flowchart LR
    B["Browser<br/>enter VWO-51"] --> PX["Proxy<br/>vite dev / Vercel fn"]
    PX -->|x-api-key injected| LF["LangFlow<br/>/api/v1/run/&lt;flow&gt;"]
    LF --> JIRA["Jira REST<br/>issue/{issue_key}"]
    JIRA --> DS["DeepSeek<br/>triage prompt"]
    DS --> B

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class B src
    class DS ai
    class PX,LF gate
    class JIRA out
```

**Q&A - why use this?**
- **Q: Why `input_type: "chat"` and not `"text"`?** A: Because the flow's entry node is a **ChatInput**. `"text"` targets a *TextInput*, which this flow does not have, so the value is dropped and the ticket key never reaches the URL. This is the single most important line in the request.
- **Q: Why a proxy instead of calling LangFlow straight from the browser?** A: The `x-api-key` header. In client-side JavaScript anyone can read it in devtools and then run your flows, which in this case means reading your Jira. The proxy injects it server-side and the browser posts same-origin, so CORS never arises either.
- **Q: What's the gotcha?** A: **A wrong request still returns HTTP 200 with a confident report.** Send `input_type: "text"` and the key is empty, so Jira gets `GET /rest/api/3/issue/`, answers **405 Method Not Allowed**, and DeepSeek dutifully triages *the error response* as though it were a bug (`Severity: High`). Nothing in the status code tells you. The tell is token count: **~150 input tokens means it read a 405; ~2,200 means it read a real ticket.**

> **Deploying the UI.** A Vercel function cannot reach `localhost:7860` - there, `localhost`
> is its own container. Either host LangFlow somewhere public or tunnel it
> (`cloudflared tunnel --url http://localhost:7860`) and set that URL as `LANGFLOW_URL`.
> Remember the flow's `APIRequest` node stores a Jira `Authorization: Basic` header, so a
> public tunnel means anyone holding the API key can read your Jira through it. The flow
> JSONs in this repo ship that header redacted to a placeholder.

</details>

[Back to contents](#contents)

## Part III · Retrieval and tool access

A model needs a way to find relevant facts and a way to request operations. Build retrieval from a single PDF up to a multi-source corpus, then expose a test catalog and a skill library through MCP.

### Chapter 10: RAG Basics

![Document chunks are ranked before an answer is written.](docs/book/images/chapter-10.webp)

Retrieval-augmented generation (RAG) gives a model selected passages to answer from. RAG Explorer lets you stop before generation. Start with its VWO requirements PDF. Inspect how extraction affects the text, where the chunk boundaries fall, and which three passages a search returns. Only then open Chat and read the prompt containing those passages. [Explorer walkthrough](chapter_10_RAG_Basics/01_RAG_Explorer/README.md)

**Change one variable.** Keep the question fixed, change chunk size or overlap and re-ingest in the local version. Compare which passage contains the complete requirement. If the needed sentence is absent from the top results, changing the answer prompt alone cannot put that sentence into the evidence. [Server implementation](chapter_10_RAG_Basics/01_RAG_Explorer/server/app.py)

<details>
<summary>The five stages, local stack and demo</summary>

**Concept:** RAG (Retrieval Augmented Generation) is how you get an LLM to answer from
*your* documents instead of its training data: split the document into chunks, turn each
chunk into a vector, and at question time retrieve the closest chunks and paste them into
the prompt.

**Why:** fine-tuning a model on a 7-page PRD is absurd, and pasting the whole document
into every prompt gets expensive and hits context limits. Retrieval sends only the 3
paragraphs that matter.

`01_RAG_Explorer` is a RAG pipeline you can *watch happen*. Every stage is on screen: the
raw extraction, the repair, the chunks, the 768-number vectors, the similarity scores, and
the verbatim prompt that reaches the model.

**Live demo: [rag-explorer-tta.vercel.app](https://rag-explorer-tta.vercel.app)**

```bash
cd chapter_10_RAG_Basics/01_RAG_Explorer
./run.sh            # http://localhost:5190
```

![RAG Explorer](docs/book/images/lab-10-01-ingest.webp)

#### The five stages

```mermaid
flowchart LR
    PDF["PDF<br/>7 pages"] --> EX["Extract<br/>pypdf"]
    EX --> NM["Normalise<br/>repair the text"]
    NM --> CH["Chunk<br/>180w / 40 overlap"]
    CH --> EM["Embed<br/>nomic · 768d"]
    EM --> ST["Store<br/>Chroma · cosine"]
    Q["Question"] --> QE["Embed the query"]
    QE --> SR{"Cosine<br/>similarity"}
    ST --> SR
    SR --> T3["Top 3 chunks"]
    T3 --> LLM["gpt-oss-120b<br/>answer from context only"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class PDF,Q src
    class EM,QE,LLM ai
    class EX,NM,CH,SR gate
    class ST,T3 out
```

Retrieval is the whole trick, and it is just arithmetic:

```js
// Both vectors are unit-normalised, so the dot product IS the cosine similarity.
const dot = (a, b) => { let s = 0; for (let i = 0; i < a.length; i++) s += a[i] * b[i]; return s; };

const top3 = chunks
  .map((c) => ({ ...c, similarity: dot(queryVector, c.vector) }))
  .sort((a, b) => b.similarity - a.similarity)
  .slice(0, 3);

// similarity = 1 - cosine_distance. No keyword matching happens anywhere:
// "how do users sign in" retrieves the chunk about *authentication*.
```

#### The step everyone skips

The bundled PRD was exported from Google Docs, and pypdf returns **one word per line**:

```
Product\n \nRequirements\n \nDocument:\n \nVWO\n \nLogin\n \nDashboard
```

Chunk that as-is and every chunk is a column of disconnected words, which embeds into
noise, which makes retrieval useless. The normaliser detects the pattern (more than 60% of
lines holding a single token) and rejoins the text, stripping 2,432 characters of junk from
this file. The UI shows raw and normalised side by side, because this is the step most
likely to quietly ruin a RAG demo and nobody ever shows it.

#### Running it two ways

The same UI detects where it is and switches engines. Everything on screen is genuinely
computed in both; only the model and its location change.

| | Local (`./run.sh`) | Hosted (Vercel) |
|---|---|---|
| Extract + chunk | pypdf, live, sliders re-run it | pre-computed at build time |
| Embeddings | `nomic-embed-text`, 768d, **Ollama** | MiniLM, 384d, **in the browser** |
| Vector search | ChromaDB | cosine in JavaScript |
| Answer | `openai/gpt-oss-120b` on Groq | same, via a rate-limited function |

Vercel cannot reach a local Ollama, and 79 vectors do not need a vector database, so the
hosted build bakes the chunk vectors at build time and embeds the query client-side.

**Q&A - why use this?**
- **Q: Where does my document actually go?** A: Locally, nowhere. Extraction, embedding and the Chroma index all run on your machine, so you can demo the entire ingest half with nothing on the wire. Only the 3 retrieved chunks reach Groq, and only when you use the Chat tab. For a confidential document that distinction is the whole argument for local embeddings.
- **Q: Why does 60% similarity count as a good match?** A: Because scores are relative, not absolute. Nomic on prose rarely passes ~0.7 for a short question against a 180-word chunk. Judge hits by their ranking against each other, never against a fixed threshold, and never show students a bare percentage without that caveat.
- **Q: What's the gotcha?** A: Chunk size is a real trade-off with no right answer. At 60 words you get sharper scores but answers truncated mid-thought; at 400 each chunk holds full context but retrieval blurs because one vector now averages too many ideas. The slider exists so you can watch it break in both directions.

> **Grounding is a prompt, not a property of the model.** Ask the explorer something the
> PRD does not cover ("what is the pricing?") and it answers *"the provided document
> excerpts do not contain any information about pricing"* instead of inventing a number.
> That comes from one line in the system prompt in `server/app.py`, not from the model
> being careful. Delete the line and it will happily make something up.

</details>

### Chapter 11: RAG Implementation

![Each test case row remains one retrievable document.](docs/book/images/chapter-11.webp)

A paragraph can be split at a sentence boundary. A test case needs its preconditions, steps and expected result together. The n8n pair lets you compare character-based splitting with one document per CSV row. Choose a case ID and check whether a retrieved passage still contains the expected result for that same ID. [100-case corpus](chapter_11_RAG_Implementation/00_NAIVE_RAG/data/) · [Side-by-side workflow exports](chapter_11_RAG_Implementation/00_NAIVE_RAG/n8n/)

**Follow the Langflow variants.** The naive export pairs ingestion and search with Astra DB. The advanced export adds a Cohere reranker to reorder candidates before the answer is generated. A reranker can promote a relevant candidate only if retrieval included it. Inspect the candidate list before judging whether the final response improved. The other exports include Chroma, revised chunking and a separate 500-case CSV. [Naive flow](chapter_11_RAG_Implementation/00_NAIVE_RAG/langflow/) · [Advanced flow](chapter_11_RAG_Implementation/01_ADVANCE_RAG/) · [Alternate and fixed flows](chapter_11_RAG_Implementation/LangFlow/)

<details>
<summary>CSV ingestion, metadata and retrieval examples</summary>

**Concept:** naive RAG built on hosted infrastructure instead of local parts: a CSV of
100 Jira test cases goes into a **Pinecone** index through OpenAI embeddings, and an n8n
AI Agent queries it as a retrieval tool.

**Why:** chapter 10 explains the mechanics on a single 7-page PRD. This chapter moves to a
corpus that is awkward in the way real corpora are awkward, a hundred short near-identical
records, and that awkwardness changes how you have to chunk.

```
chapter_11_RAG_Implementation/00_NAIVE_RAG/
├── Prompt.md                                       # the thread that generated the corpus
├── data/Wingify_Login_100_Jira_Test_Cases.csv      # 100 cases, 18 fields, ~30k words
└── n8n/
    ├── 01_Naive_RAG.json                           # 15 nodes: blind text splitting
    └── 01_Naive_RAG - Complete Test Cases.json     # 20 nodes: one document per row
```

The CSV contains 100 cases across ten categories, ten per category. For example, email validation and password recovery each have their own rows and expected results.

Stack: Pinecone index `airagnew`, namespace `wingify-login-v2`, embeddings from
`text-embedding-3-large`, answers from `gpt-5-mini`.

#### Two workflows, one lesson

Both files have the same two halves: a form upload that ingests, and a chat trigger whose
agent retrieves. The difference is entirely in how the CSV becomes documents.

```mermaid
flowchart LR
    F["Form upload<br/>Testcase Path"] --> V1{"How does the CSV<br/>become documents?"}
    V1 -->|"01_Naive_RAG<br/>15 nodes"| SPL["Recursive Character<br/>Text Splitter, defaults"]
    V1 -->|"01_Naive_RAG -<br/>Complete Test Cases<br/>20 nodes"| EX["Extract CSV Rows<br/>enableBOM: true"]
    EX --> BLD["Build Test Case Documents<br/>one doc per row + metadata"]
    BLD --> LOOP["Loop One Test Case"]
    SPL --> PC[("Pinecone<br/>airagnew / wingify-login-v2")]
    LOOP --> PC
    C["Chat trigger"] --> AG["AI Agent<br/>gpt-5-mini"]
    AG -->|retrieval tool| PC
    PC --> AG
    AG --> ANS["Grounded answer"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class F,C src
    class AG ai
    class V1,SPL,EX,BLD,LOOP gate
    class PC,ANS out
```

#### Why one document per row

A test case is already a self-contained unit of about 765 characters. Turn the whole CSV
into one text blob and let a character splitter cut it every N characters, and the cuts
land mid-case: half of TC-014's expected result gets glued to the start of TC-015's
preconditions. The embedding for that fragment describes nothing real, and retrieval
returns it for neither case.

So the second workflow never splits text. It builds one document per row and attaches the
row's own fields as Pinecone metadata:

```js
// Build Test Case Documents - strips the BOM, then keeps each case whole
const fields = ['Test Case ID', 'Summary', 'Category', 'Scenario Type', 'Priority',
  'Preconditions', 'Test Data', 'Test Steps', 'Expected Result',
  'Execution Status', 'Assumptions / Applicability'];

return $input.all().map((item) => {
  // Excel writes a UTF-8 BOM, so the first header is "﻿Test Case ID"
  const row = Object.fromEntries(
    Object.entries(item.json).map(([k, v]) => [k.replace(/^﻿/, '').trim(), v])
  );
  return { json: {
    text: fields.map((f) => `${f}: ${row[f] ?? ''}`).join('\n'),
    tc_id: row['Test Case ID'],
    category: row['Category'],
    scenario_type: row['Scenario Type'],
    priority: row['Priority'],
  }};
});
```

That metadata is the payoff. Once `category` and `scenario_type` are on every vector, you
can filter before you rank, which is what saves you when a hundred records all share the
same vocabulary.

**Q&A - why use this?**
- **Q: When do I reach for Pinecone over the local Chroma in chapter 10?** A: When the index has to outlive the process and be reachable from somewhere that is not your laptop. Chapter 10's Chroma file is perfect for one machine and useless to an n8n cloud workflow, which is exactly why this chapter switched.
- **Q: What does one-document-per-row replace?** A: The default Recursive Character Text Splitter, which is the right tool for prose and the wrong tool for records. If your rows are already atomic, splitting by character count can only damage them.
- **Q: What's the gotcha?** A: **A hundred near-identical records is the hard case for retrieval.** Every row says login, password, email, sign in, so the vectors cluster tightly and similarity scores compress into a narrow band where top-k barely discriminates. This is the point where metadata filtering, reranking, or hybrid keyword-plus-vector search stop being optional. Naive RAG is the baseline here, not the destination.

> **The CSV has a UTF-8 BOM.** The first column reads as `﻿"Test Case ID"`, so
> `row["Test Case ID"]` throws a `KeyError` against a header that looks perfectly correct
> in every editor. Both workflows handle it, `Extract CSV Rows` with `enableBOM: true` and
> the Code node with `replace(/^﻿/, '')`. In Python it is `encoding="utf-8-sig"`.

</details>

### Chapter 12: QABuddy, Hybrid RAG for QA

![Keyword and vector search converge on ranked evidence.](docs/book/images/chapter-12.webp)

A ticket ID, a stack-trace fragment and a natural-language description can refer to the same incident. Keyword ranking helps preserve exact identifiers. Dense retrieval finds passages expressed in different words. QABuddy combines those rankings, reranks candidates, and attaches source references to the answer. [QABuddy architecture and evaluation](chapter_12_RAG_QA_BuddyAI/README.md) · [Qdrant hybrid queries](https://qdrant.tech/documentation/concepts/hybrid-queries/)

**Investigate a failed login.** Start with the sample CI login ticket, then look for corroboration in the Jenkins logs. Follow the retrieval trace to see whether each source was available to the generator. An empty top-k result tells you which passages were returned. To establish that a test does not exist, check the relevant catalog directly. [Sample ticket](chapter_12_RAG_QA_BuddyAI/data/01_JIRA_Tickets/QAB-101_CI_login_IP_block.md) · [Logs](chapter_12_RAG_QA_BuddyAI/data/06_Jenkins_Logs/) · [Golden questions](chapter_12_RAG_QA_BuddyAI/eval/golden.yaml)

<details>
<summary>Search design, evaluation results and deployment</summary>

**Concept:** QABuddy.ai is a self-hosted RAG over everything a QA team owns: the Selenium
and Playwright frameworks, 500 test cases, Jira bugs, the PRD, meeting notes, Lucid charts
and Jenkins logs. One question gets one answer with numbered citations to the exact
ticket, log line or method.

**Why:** chapter 11 ended on its own gotcha: with near-identical records, pure vector
search stops discriminating. Real QA questions also name things that embeddings blur
(`VWO-33`, `testLoginPositiveVWO`, build `#142`), span several sources at once, and
sometimes ask about absence ("which features have no test cases?"), which top-k search
cannot answer at all.

**Live demo: [qabuddy-ai-nine.vercel.app](https://qabuddy-ai-nine.vercel.app)**

```bash
git clone --recurse-submodules https://github.com/PramodDutta/AITesterBlueprint4x
cd AITesterBlueprint4x/chapter_12_RAG_QA_BuddyAI
./run.sh            # Qdrant + Ollama, ingests on first run, http://localhost:8300
```

The two framework repos are git submodules; `run.sh` fetches them if you cloned without
`--recurse-submodules`.

![QABuddy answering an RCA question with citations](docs/book/images/lab-12-rca-answer.webp)

#### Five decisions

| Decision | Choice | Why |
|---|---|---|
| Embedding model | Qwen3-Embedding-4B on Ollama, 1024 dims | Top-ranked family on MTEB multilingual, reads code, 32K-token input, Apache 2.0 |
| Vector database | Qdrant | Dense and BM25 sparse vectors plus RRF fusion in one request, payload filters, single binary |
| Chunking | Along the unit a QA engineer asks about | One row per test case, one chunk per Jira comment, heading-aware PRD sections, AST-aware code, failure windows in logs |
| Reranker | bge-reranker-v2-m3 | Re-reads the fused top 24 with the question and keeps the best |
| Answer LLM | gpt-oss-120b on Groq | Fast, cheap, follows "cite or refuse" rules |

Six modes shape both retrieval and the answer: Ask anything, Failure analysis (RCA), Test
design and gaps, Bug triage, Framework coding help, and Traceability (RTM). The chapter
[README](chapter_12_RAG_QA_BuddyAI/README.md) has the per-source chunk sizes, the
preprocessing rules and the deployment plan.

#### Hybrid retrieval, measured

```mermaid
flowchart LR
    Q["Question + mode"] --> X["Exact id lookup<br/>VWO-33, LOGIN-002"]
    Q --> D["Qwen3 dense<br/>1024d"]
    Q --> B["Code-aware BM25<br/>loginToVWO -> login, vwo"]
    D --> F{"Qdrant<br/>RRF fusion"}
    B --> F
    F --> R["bge-reranker-v2-m3<br/>top 24"]
    X --> R
    R --> S["Select: quotas,<br/>source caps, 3.5k tokens"]
    S --> L["gpt-oss-120b<br/>cite or refuse"]
    L --> A["Answer with [n] citations<br/>+ retrieval trace"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class Q src
    class D,R,L ai
    class X,B,F,S gate
    class A out
```

Dense search, BM25 and their fusion run as one batched Qdrant request. It also returns each
retriever's own ranking, which is how the UI can show why every candidate was kept or dropped:

```python
# qabuddy/store.py: one round trip, three result lists
reqs = [
    models.QueryRequest(query=dense, using="dense", limit=prefetch_k, filter=flt, with_payload=False),
    models.QueryRequest(query=sv, using="bm25", limit=prefetch_k, filter=flt, with_payload=False),
    models.QueryRequest(
        prefetch=[
            models.Prefetch(query=dense, using="dense", limit=prefetch_k, filter=flt),
            models.Prefetch(query=sv, using="bm25", limit=prefetch_k, filter=flt),
        ],
        query=models.FusionQuery(fusion=models.Fusion.RRF),
        limit=fused_k,
        with_payload=True,
    ),
]
dense_res, sparse_res, fused_res = client().query_batch_points(s.collection, requests=reqs)
```

On a 24-question golden set (`./run.sh eval`):

| Retriever | hit@6 | MRR |
|---|---|---|
| dense only (Qwen3) | 100% | 0.83 |
| BM25 only | 100% | 0.88 |
| hybrid (RRF) | 100% | 0.91 |
| full (ids + hybrid + rerank) | 100% | 0.91 |

Every retriever finds the answer somewhere in the top 6; they differ in how high they rank
it. "Is testLoginPositiveVWO flaky?" puts ticket QAB-102 at **#31 by meaning but #2 by
keyword**: a method name is a string, not a concept.

![Retrieval trace: dense, BM25, RRF and rerank for every candidate](docs/book/images/lab-12-retrieval-trace.webp)

#### Top-k cannot prove absence

"Which PRD features have no test cases?" retrieves the six most similar rows and never sees
the missing ones. The fix happens at ingest: QABuddy writes inventory chunks (one
repository summary, one chunk per test module listing every scenario, one outline per long
document), and the gap and RTM modes pin them into the context with per-source quotas.
With the inventory in view the model can say what is missing. On this data it reported
that **none of the 70 A/B testing cases are automated**.

**Q&A - why use this?**
- **Q: When is pure vector search enough?** A: For prose questions over prose. As soon as questions carry identifiers (ticket keys, test ids, method names, build numbers), keyword search and exact-id lookup earn their place, and fusion means you never have to pick one.
- **Q: What does the reranker add if hybrid already finds everything?** A: It decides which 6-8 chunks the LLM actually reads. Retrieval metrics tie here; answers do not, because a cross-encoder reads the question and the chunk together instead of comparing two precomputed vectors.
- **Q: What's the gotcha?** A: **Groq's on-demand tier allows 8,000 tokens per minute and counts the `max_tokens` reservation**, so one key serves about two answers a minute. QABuddy retries on a 429 and reports the wait separately from latency, but a team needs a paid tier or a self-hosted model.

> **The hosted demo is honest about what it is.** Vercel cannot reach a laptop's Qdrant,
> Ollama or reranker, so the example questions replay recorded runs of the full pipeline
> (traces included), and new questions run BM25 in the browser plus a rate-limited Groq
> function, labelled as such in the UI. The DigitalOcean deployment (Docker Compose plus
> Caddy for HTTPS and a login) is in [`deploy/DEPLOY.md`](chapter_12_RAG_QA_BuddyAI/deploy/DEPLOY.md):
> written, not yet run end to end.

What is left: [`Todo_List.md`](chapter_12_RAG_QA_BuddyAI/Todo_List.md) is the phase roadmap
(auto-ingestion, caching, pipeline tests, cloud deployment, then Figma and screenshots), and
[`PENDING_TASKS.md`](chapter_12_RAG_QA_BuddyAI/PENDING_TASKS.md) breaks the open work into 24
prioritised tasks, each with a "done when".

</details>

### Chapter 13: MCP Basics

![An MCP client discovers tools, resources and prompts on a server.](docs/book/images/chapter-13.webp)

Suppose an assistant needs the highest-priority login tests. How does it discover the operation, know which inputs are valid and obtain the records? The Model Context Protocol gives the host a client connection to a server that advertises its capabilities. A **tool** performs an operation, a **resource** exposes readable context, and a **prompt** provides a reusable interaction template. [Course notes](chapter_13_MCP_Basics/MCP_Inspector.md) · [MCP server concepts](https://modelcontextprotocol.io/docs/learn/server-concepts)

**Inspect before invoking.** For a catalog search, identify the tool's name, input schema and returned fields. Then identify which catalog material could instead be read by URI. These choices become two working servers in the next chapter.

<details>
<summary>Protocol roles and QA use cases</summary>

**Concept:** MCP (Model Context Protocol) is an open standard that connects AI applications
(Claude Code, Codex, Cursor, Windsurf, Kiro) to external systems (Jira, Slack, Playwright,
Selenium, GitHub, databases). An **MCP server** exposes tools, resources and prompts once, and
every MCP-capable app can use them.

**Why:** an LLM on its own is only a brain with knowledge. An AI agent is brain + memory +
tools, and MCP is how it gets the tools without a custom integration for every app and every
system.

The class notes are in [`MCP_Inspector.md`](chapter_13_MCP_Basics/MCP_Inspector.md): MCP vs API,
the host/client/server roles, how to install the Playwright MCP, two ways to build your own
(vibe coding with prompts, or Python with FastMCP), the TestCreator MCP plan, and 25+ MCP ideas.

```mermaid
flowchart LR
    subgraph HOST["MCP host: Claude Code, Cursor, VS Code"]
        LLM["LLM<br/>the brain"] --> CL["MCP client<br/>1:1 per server"]
    end
    CL --> S["MCP server"]
    S --> T["Tools<br/>verbs, like POST"]
    S --> R["Resources<br/>nouns, like GET"]
    S --> P["Prompts<br/>reusable recipes"]
    T --> EXT["External systems<br/>Playwright, Jira, DB"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class LLM ai
    class CL,S gate
    class T,R,P ai
    class EXT out
```

#### Tools, resources and prompts

| Primitive | Think of it as | Example | API analogy |
|---|---|---|---|
| Tool | A verb the agent executes | create a Jira issue, run a test, click a button | POST |
| Resource | A read-only noun for context | a file list, today's test plan, a style guide | GET |
| Prompt | A reusable recipe on the server | `/test-review`, `/bug-triage` with arguments | none, user-triggered |

The fastest way to feel MCP is to add an existing server. The Playwright MCP gives an AI a real
browser:

```bash
# Claude Code
claude mcp add playwright -- npx @playwright/mcp@latest
```

```jsonc
// .vscode/mcp.json (VS Code)
{
  "servers": {
    "playwright": { "type": "stdio", "command": "npx", "args": ["@playwright/mcp@latest"] }
  }
}
```

#### 25+ MCP ideas for QA

The notes list 25 servers worth building, in three groups:
- **Manual tester wins:** test case generator, test repository search, bug report writer, requirement ambiguity checker, test data factory.
- **Automation tester wins:** flaky test intelligence, failure RCA, locator healer, API contract server, test impact analysis.
- **Team-level servers:** a test management bridge across TestRail, Zephyr, Xray and Qase; QA metrics; a shared QA prompt library.

Chapter 14 builds two of them.

**Q&A - why use this?**
- **Q: Why MCP and not just an API?** A: An API is for programs you write against it. MCP is for AI apps: one server works in Claude Code, Cursor and Codex unchanged, and the model discovers what it can do from the tool descriptions.
- **Q: Should my feature be a tool, a resource or a prompt?** A: A tool if it does something, a resource if it only provides context to read, a prompt if it is a recipe a person starts on purpose.
- **Q: What's the gotcha?** A: The model chooses tools by reading their names and descriptions. Vague or overlapping tools make it pick the wrong one, so tool design matters as much as the code behind it.

</details>

### Chapter 14: MCP Servers by Vibe Coding

![Two MCP servers expose test cases and QA skills to a client.](docs/book/images/chapter-14.webp)

The two servers answer different questions. “Which Heatmaps tests should I run first?” targets the TestCreator catalog of 5,000 cases. “Which skill helps me design a test?” targets TestSkill Finder's library of 100 skills. Even a well-formed request produces the wrong *kind* of result if the client picks the wrong catalog. [TestCreator tools](chapter_14_MCP_Create_VIBE/testcase-creator-mcp/README.md) · [TestSkill Finder tools](chapter_14_MCP_Create_VIBE/testskill-finder-mcp/README.md)

**Check one ranked answer.** Pick a module, request its top tests and inspect how the ranking code orders two of them. Then trace a skill query through the separate search implementation. You can test both retrieval decisions against known records before involving an assistant. [Test ranking](chapter_14_MCP_Create_VIBE/testcase-creator-mcp/src/tc_mcp/ranking.py) · [Skill search](chapter_14_MCP_Create_VIBE/testskill-finder-mcp/src/tsf_mcp/search.py)

<details>
<summary>Server tools, resources, search and client setup</summary>

This chapter builds two MCP servers by talking to Claude Code, from first prompt to pushed code:
**TestCreator MCP** turns a 5,000-row test case CSV into 21 tools, and **TestSkill Finder MCP**
lets any LLM search and use a library of 100 QA agent skills. Every prompt is in
[`02_prompt.md`](chapter_14_MCP_Create_VIBE/02_prompt.md).

![TestCreator MCP: 5,000 test cases, 21 tools, top tests, smoke suites and Gherkin](docs/book/images/lab-14-testcase-creator-hero.webp)

**Concept:** TestCreator MCP (TC MCP) is an MCP server, built with FastMCP 4.1, that turns a
5,000-row VWO test case CSV into 21 tools any MCP client can call. You can find tests by
module, priority, type, browser or device, rank what to run first, build smoke, sanity and
regression suites, find duplicates and coverage gaps, write new tests in the catalog format,
and export to Jira CSV, Markdown, Gherkin or Playwright stubs.

**Why:** a test catalog is too big to paste into a chat (about 950k tokens). Tools let the
assistant ask for exactly the 20 rows and the exact counts it needs, and any QA or dev can
share the same server.

The design, from data profile to phased build plan, is in
[`01_TestCreatorMCP.plan.md`](chapter_14_MCP_Create_VIBE/01_TestCreatorMCP.plan.md).

```bash
cd chapter_14_MCP_Create_VIBE/testcase-creator-mcp
uv sync && uv run pytest -q                        # 33 tests
uv run tc-mcp --transport http --port 8000        # http://127.0.0.1:8000/mcp
npx @modelcontextprotocol/inspector --transport http --server-url http://127.0.0.1:8000/mcp
```

#### Data first, then tools

The first prompt said "don't code", so the CSV was profiled before any tool was designed.
What it found shaped the server:

| Finding | Design response |
|---|---|
| Only 1,520 unique scenarios behind 5,000 rows, 466 exact duplicates | "Top N" keeps the best variant per scenario and spreads picks across features, so the top 10 is not 10 browser copies of one test. `find_duplicate_tests` lists them for cleanup |
| 415 Deprecated tests | Hidden by default in every tool, unless you ask for them |
| `A/B Testing` labels saved as `a`, `regression` doubled on Regression rows | Labels are repaired at load time. The source CSV is never edited |
| About 190 tokens per full row | Responses are capped at 100 compact rows or 25 full rows, with pagination |
| Users type `ab testing`, `sdk`, `safari`, `ios` | A resolver maps loose input to exact values and answers typos with "Did you mean 'Reports'?" |

```mermaid
flowchart LR
    C["MCP client<br/>Inspector, Claude Code, VS Code"] --> T{"stdio or<br/>stateless HTTP"}
    T --> TL["21 tools<br/>FastMCP 4.1"]
    TL --> RS["Resolver<br/>'ab' -> A/B Testing"]
    RS --> RP["Repository<br/>5,000 rows in memory"]
    CSV["vwo_5000_test_cases.csv<br/>read-only"] --> RP
    OV["tc_additions.csv<br/>overlay for writes"] --> RP
    RP --> RK["Ranking<br/>priority + status + type<br/>minus feature penalty"]
    RK --> O["Ranked rows<br/>with rank_reason"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class C,CSV,OV src
    class TL,RP ai
    class T,RS,RK gate
    class O out
```

A tool is a plain Python function. FastMCP turns the type hints into the JSON schema the
client sees, and the docstring into the description the LLM uses to choose the tool:

```python
# src/tc_mcp/tools/search.py (trimmed)
@mcp.tool(annotations=READ_ONLY, tags={"search", "planning"})
def get_top_tests_for_module(
    module: Annotated[str, Field(description="Module name, e.g. 'Reports', 'A/B Testing'. Aliases like 'ab', 'sdk' work.")],
    count: Annotated[int, Field(ge=1, le=50, description="How many tests to return (1-50).")] = 10,
    browser: Annotated[str | None, Field(description="Only this browser, e.g. 'Safari 19'.")] = None,
) -> dict[str, Any]:
    """Answer 'which tests should I run first for <module>?'. Returns a ranked shortlist,
    each row with a score and a rank_reason."""
    r = repo()
    resolved = resolve_module(module, r.modules)
    flt = TestFilter(module=resolved, browser=browser, status=["Ready", "Automated"], include_duplicates=False)
    rows, applied = r.filter(flt)
    picks = ranking.rank(rows, count, unique_scenarios=True)
    return {"module": resolved, "results": [p.as_dict() for p in picks]}
```

#### The 21 tools

| Group | Tools |
|---|---|
| Discovery | `list_modules`, `get_filter_options`, `get_test_stats` |
| Find | `get_test_case`, `search_test_cases`, `search_by_keyword`, `get_top_tests_for_module`, `get_similar_test_cases` |
| Planning | `build_test_suite`, `get_browser_device_matrix`, `get_automation_candidates`, `estimate_execution_effort` |
| Quality | `find_duplicate_tests`, `find_coverage_gaps`, `validate_test_case` |
| Authoring | `get_test_case_template`, `add_test_cases`, `update_test_case` |
| Export | `export_test_cases`, `convert_to_gherkin`, `generate_automation_stub` |

There are also 4 resources (`tc://schema`, `tc://modules`, `tc://stats/summary`,
`tc://test/{issue_key}`) and 3 prompts (`generate_test_cases`, `plan_release_run`,
`review_module_coverage`). The two write tools are hidden unless the server starts with
`--allow-write`, and even then they default to `dry_run=true`.

#### Connect from any MCP client

| Client | Connection |
|---|---|
| MCP Inspector | `npx @modelcontextprotocol/inspector --transport http --server-url http://127.0.0.1:8000/mcp` |
| Claude Code | `claude mcp add tc-mcp -- uv run --directory /ABS/PATH/chapter_14_MCP_Create_VIBE/testcase-creator-mcp tc-mcp` |
| VS Code (`.vscode/mcp.json`) | `{ "servers": { "tc-mcp": { "type": "http", "url": "http://127.0.0.1:8000/mcp" } } }` |
| No clone needed | `uvx --from "git+https://github.com/PramodDutta/AITesterBlueprint4x#subdirectory=chapter_14_MCP_Create_VIBE/testcase-creator-mcp" tc-mcp` |

Calling it from Python, with output from the real data:

```python
import asyncio
from fastmcp import Client

async def main():
    async with Client("http://127.0.0.1:8000/mcp") as client:
        top = await client.call_tool("get_top_tests_for_module", {"module": "Reports", "count": 3})
        for row in top.data["results"]:
            print(row["key"], row["rank_reason"])

asyncio.run(main())
# VWO-1029 Highest · Ready · Functional (score 56); 1st pick for feature 'scheduled email'
# VWO-3012 Highest · Ready · Functional (score 56); 1st pick for feature 'segment report'
# VWO-4898 Highest · Ready · Functional (score 56); 1st pick for feature 'report export'
```

The chapter [README](chapter_14_MCP_Create_VIBE/testcase-creator-mcp/README.md) has every
other option: Claude Desktop, Cursor, and a shared server with a bearer token.

#### Sharing it with students over a tunnel

A Cloudflare quick tunnel gives the local server a public HTTPS URL for as long as it runs:

```bash
uv run tc-mcp --transport http --port 8000        # read-only by default
cloudflared tunnel --url http://127.0.0.1:8000    # prints https://<random>.trycloudflare.com
```

In class, 14 students connected with MCP clients, and about 20 opened the link in a browser
and got `Bad Request: Missing session ID`. An MCP URL is not a web page: a browser sends a
plain `GET`, which the MCP transport rejects. There were two fixes. HTTP mode now runs
**stateless** (the tools keep no per-user state, so no session ID is needed), and a small ASGI
middleware ([`landing.py`](chapter_14_MCP_Create_VIBE/testcase-creator-mcp/src/tc_mcp/landing.py))
shows browsers a "how to connect" page. Stopping the tunnel takes the URL offline immediately.

**Q&A - why use this?**
- **Q: Why not just give the LLM the CSV?** A: 5,000 rows is about 950k tokens. Through tools, a question like "top 5 for Reports on Safari" costs one call and about 1k tokens, and counts come from code instead of the model's guess.
- **Q: Why does the server never call an LLM?** A: The client's model already reasons and writes. Keeping the server deterministic means it is free, works offline, needs no API keys to share, and gives the same answer every time.
- **Q: What's the gotcha?** A: Duplicates. Sorting 5,000 rows by priority gives you the same scenario on four browsers. Profile the data before designing tools: the 1,520 unique scenarios, not the 5,000 rows, are what the ranking has to work with.

#### TestSkill Finder MCP: 100 QA skills for any LLM

![TestSkill Finder MCP: 100 QA skills, find the right skill, use it from any LLM](docs/book/images/lab-14-testskill-finder-hero.webp)

**Concept:** TestSkill Finder MCP serves a folder of 100 agent skills (each a `SKILL.md` with
YAML frontmatter and instructions) to any MCP client. It searches them by keyword or by a
plain-English task, chains them across the STLC, and exposes every skill as a prompt and a
resource. The [`skills/`](chapter_14_MCP_Create_VIBE/testskill-finder-mcp/skills/) folder is
the source of truth, and the server reloads whenever it changes.

**Why:** a skill library only helps if people can find the right skill at the moment they
need it, from whatever assistant they use. "Test case creator" should land on
`test-case-writer` even though no word matches exactly.

```bash
cd chapter_14_MCP_Create_VIBE/testskill-finder-mcp
uv sync && uv run pytest -q                                   # 42 tests
uv run testskill-finder-mcp --transport http                  # http://127.0.0.1:8110/mcp
npx @modelcontextprotocol/inspector --transport http --server-url http://127.0.0.1:8110/mcp
```

**Where the 100 skills come from:**
- **36 are synced** from [PramodDutta/skillmasterclass](https://github.com/PramodDutta/skillmasterclass/tree/main/skillmasterclass/skills) by the server's own `tsf-mcp sync`: 14 STLC skills, 11 Playwright and 11 Selenium.
- **64 were added** in the same format: 18 more STLC skills, plus packs for Cypress (8), API (6), performance (6), security (6), LLM evaluation (7), AI agents (5), MCP (5) and automation (3).
- The full list is in [`CATALOG.md`](chapter_14_MCP_Create_VIBE/testskill-finder-mcp/skills/CATALOG.md).

![STLC Skill Map: the 7 phases the lifecycle skills follow](docs/book/images/lab-14-stlc-skill-map.webp)

```mermaid
flowchart LR
    GH["skillmasterclass<br/>36 upstream skills"] -->|tsf-mcp sync| SK["skills/ folder<br/>100 SKILL.md"]
    NEW["64 new skills<br/>same format"] --> SK
    SK --> CAT["Catalog<br/>parse + auto-reload"]
    CAT --> IDX["Search index<br/>stems, synonyms, field weights"]
    IDX --> T["15 tools"]
    CAT --> P["103 prompts<br/>one per skill"]
    CAT --> R["Resources<br/>skill://name"]
    T --> LLM["Any LLM<br/>Claude, Copilot, Cursor"]
    P --> LLM
    R --> LLM

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class GH,NEW src
    class T,P,R ai
    class SK,CAT,IDX gate
    class LLM out
```

| Group | Tools |
|---|---|
| Discover | `list_categories`, `list_skills`, `get_catalog_stats` |
| Find | `search_skills`, `find_skill_for_task`, `get_skill`, `get_skill_file`, `get_related_skills`, `compare_skills` |
| Workflow | `suggest_skill_chain`, `get_stlc_pipeline`, `export_skill` (Claude Code, Copilot, Cursor) |
| Quality and write | `validate_skills`, plus `create_skill` and `sync_skills_from_github` when started with `--allow-write` |

Asking from Python, with output from the live server:

```python
import asyncio
from fastmcp import Client

async def main():
    async with Client("http://127.0.0.1:8110/mcp") as client:
        hits = await client.call_tool("find_skill_for_task", {"task": "evaluate my RAG chatbot answers with DeepEval", "top_k": 2})
        for row in hits.data["results"]:
            print(row["rank"], row["name"], "|", row["category"])

asyncio.run(main())
# 1 rag-evaluation-designer | LLM Evaluation
# 2 deepeval-test-writer | LLM Evaluation
```

#### How skill search works

| Query | Top result | Why it matches |
|---|---|---|
| Playwright API | `pw-api-tester` | `pw` is expanded to playwright, and both words are in the name |
| test case creator | `test-case-writer` | creator, writer and generator are one synonym group after stemming |
| test plan creator | `test-plan-generator` | the same synonym group, plus "test plan" in the name |
| test strategy | `test-strategy-designer` | exact name match, which weighs 6x the body |
| k6 load test | `k6-load-test-generator` | `k6` and `load` are in the performance synonym group |

Each skill is scored as term weight x IDF x field weight. The field weights are:

| Field | Weight |
|---|---|
| Name | 6 |
| Title | 4 |
| Trigger phrases | 3 |
| Category | 3 |
| Description | 2 |
| When to use | 1.5 |
| Body | 0.5 |

That score is then scaled by how many of your own words matched. `find_skill_for_task` also
compares your sentence with each skill's quoted "Use when ..." phrases. The 17 golden queries
above are pinned in tests, so a change to the scoring that breaks them fails the build.

**Q&A - why use this?**
- **Q: Why an MCP server instead of copying skills into `~/.claude/skills`?** A: Installed skills live on one machine and work with one agent. The server gives one searchable catalog to Claude, Copilot, Cursor or any LLM. `export_skill` still produces the folder, Copilot prompt file or Cursor rule when you want a skill installed.
- **Q: How do I add my own skill?** A: Drop a folder with a `SKILL.md` into the right phase or `framework-packs/<pack>-pack/` and run `uv run tsf-mcp validate`, or call `create_skill` on a server started with `--allow-write`. The server picks it up without a restart, and the skill gets its own prompt.
- **Q: What's the gotcha?** A: Upstream skills don't all share one exact layout (`test-plan-generator` writes "Workflow (follow in order)" with `### 1.` steps), so the parser matches headings by prefix. Sync also downloads files from the internet: it only writes inside `skills/`, refuses path traversal, never touches local skills, and never runs the scripts it downloads.

#### Files in this chapter

| File | What it is |
|---|---|
| [`00_Objective.md`](chapter_14_MCP_Create_VIBE/00_Objective.md) | The goal: tests by priority, module, min/max limits, top tests per module |
| [`01_TestCreatorMCP.plan.md`](chapter_14_MCP_Create_VIBE/01_TestCreatorMCP.plan.md) | Data profile, the 21-tool catalog, ranking formula, sharing options, phases |
| [`02_prompt.md`](chapter_14_MCP_Create_VIBE/02_prompt.md) | Every prompt used to build both servers, in order, with what happened |
| [`data/vwo_5000_test_cases.csv`](chapter_14_MCP_Create_VIBE/data/vwo_5000_test_cases.csv) | The catalog: 5,000 tests, 17 modules, 72 features |
| [`testcase-creator-mcp/`](chapter_14_MCP_Create_VIBE/testcase-creator-mcp/) | The FastMCP server: `src/tc_mcp/` (tools, repository, ranking, validation) and `tests/` |
| [`learnings/2026-10-10-csv-catalog-to-mcp-server.md`](learnings/2026-10-10-csv-catalog-to-mcp-server.md) | The approach and judgment calls, written down for reuse |
| [`testskill-finder-mcp/`](chapter_14_MCP_Create_VIBE/testskill-finder-mcp/) | The second server: `src/tsf_mcp/` (catalog, search, sync, tools, prompts) and `tests/` |
| [`testskill-finder-mcp/skills/`](chapter_14_MCP_Create_VIBE/testskill-finder-mcp/skills/) | The source of truth: 100 skills across 7 STLC phases and 10 packs, plus `CATALOG.md` |
| [`assets/`](chapter_14_MCP_Create_VIBE/assets/) | Three hand-drawn images rendered with Codex, with the briefs used to render them |
| [`learnings/2026-10-10-skill-library-mcp.md`](learnings/2026-10-10-skill-library-mcp.md) | How the skill finder was built: parallel writers, golden queries, sync safety |

</details>

[Back to contents](#contents)

## Part IV · Python and browser agents

Move from an assertion you can check by hand to a multi-agent browser run. At each step, keep the evidence needed to review a verdict.

### Chapter 15: Python and PyTest

![A Python function produces a value that an assertion checks.](docs/book/images/chapter-15.webp)

Start with a question whose answer you can predict. Exercise 46 reads three strings, converts them to integers, branches on comparisons and prints the largest number. Try 10, 12 and 11. Then try two equal maxima and inspect the use of `>=`. You have just designed a normal case and a boundary case for a small program. [Find the maximum](chapter_15_Python_PyTest/ex_06_Conditions/46.py)

**Turn a prediction into a test.** Follow the numbered labs below from values and loops through functions, collections, classes, exceptions and packages. In the final pytest lab, `test_179.py` deliberately includes two passing comparisons and one failing comparison. Read the failing line and the values pytest reports. That distinction between an observed value and an expected one returns in the evaluation chapters. [Pytest exercise](chapter_15_Python_PyTest/ex_18_OOPs_Python/12_PyTest/test_179.py) · [How pytest reports assertions](https://docs.pytest.org/en/stable/how-to/assert.html)

<details>
<summary>Numbered Python labs, code examples and pytest exercises</summary>

Jump to the [exercise map](#the-exercises-so-far), [conditions](#conditions-ex_06), [functions](#functions-ex_10), [collections](#lists-ex_14), [classes](#classes-and-objects-ex_18), [exceptions](#exceptions-ex_18) or [pytest](#pytest-basics-ex_18).

**Concept:** Python foundations for testers, as small numbered scripts you run one by one:
printing, comments, keywords, identifiers, literals, variables, data types, user input,
operators, conditions, `match`, loops, functions, scope, decorators, type conversion,
lambdas, lists, tuples, sets, `map` and `filter`, dictionaries, classes, constructors,
encapsulation, inheritance, polymorphism, abstraction, static members, exceptions, the `os`
module and packages, then PyTest and installing packages with pip or uv.

**Why:** everything from here on (FastMCP in chapter 14, CrewAI, LangChain, LangGraph, DeepEval)
is Python, so the basics have to be automatic first.

```bash
cd chapter_15_Python_PyTest
python3 ex_01_Python_Basics/003_PrintCommand.py

# scripts that call input() wait for you to type; pipe the answers in to run them unattended
printf '10\n12\n11\n' | python3 ex_06_Conditions/46.py     # prints 12
```

#### The exercises so far

| Folder | Scripts | Covers |
|---|---|---|
| [`ex_01_Python_Basics/`](chapter_15_Python_PyTest/ex_01_Python_Basics/) | 001-003 | `print()`, comments, `sep` and `end` |
| [`ex_02_Keywords_Identifier/`](chapter_15_Python_PyTest/ex_02_Keywords_Identifier/) | 004-015 | keywords (`keyword.kwlist`), identifiers, variables, `type()`, dynamic typing, complex numbers, multiple assignment, operator precedence (BODMAS), `max()`/`min()`, string + int |
| [`ex_03_Literals/`](chapter_15_Python_PyTest/ex_03_Literals/) | 16-18 | literals, `#` comments, triple-quoted blocks |
| [`ex_04_Literals_DT_UI_BF/`](chapter_15_Python_PyTest/ex_04_Literals_DT_UI_BF/) | 19-30 | data types, user input (`input()`), built-in functions (`max`, `min`, `pow`, `abs`, `len`), strings and `+`, binary/octal/hex/complex literals, escape sequences, raw strings, two practice tasks |
| [`ex_05_Operators/`](chapter_15_Python_PyTest/ex_05_Operators/) | 31-43 | arithmetic, comparison, logical, power, `+=` and friends, ternary, membership (`in`), the `math` module |
| [`ex_06_Conditions/`](chapter_15_Python_PyTest/ex_06_Conditions/) | 44-46 | `if`/`else`, nested `if`, `if`/`elif`/`else` |
| [`ex_07_Match/`](chapter_15_Python_PyTest/ex_07_Match/) | 47-49 | `match`/`case`, `\|` alternatives, the `_` wildcard, tuple patterns that capture values |
| [`ex_08_Loops/`](chapter_15_Python_PyTest/ex_08_Loops/) | 50-54 | `for` loops, `range(start, stop, step)`, counting down, looping over test ids |
| [`ex_09_While_loop/`](chapter_15_Python_PyTest/ex_09_While_loop/) | 55-64 | `while`, `break`, `continue`, `pass`, the loop `else`, nested loops, even and odd filters |
| [`ex_10_Functions/`](chapter_15_Python_PyTest/ex_10_Functions/) | 64-79 | `def` and calling, parameters vs arguments, the four function types, `return`, default and keyword arguments, multiple return values, `*args` |
| [`ex_11_Functions_Global/`](chapter_15_Python_PyTest/ex_11_Functions_Global/) | 80-82 | local vs global scope, `NameError` outside a function, nested functions, shadowing |
| [`ex_12_Decorator_TypeConversion/`](chapter_15_Python_PyTest/ex_12_Decorator_TypeConversion/) | 83-89 | decorators: the wrapper pattern, `@` syntax, before and after steps around a UI test, a timing decorator, stacking two decorators; type conversion with `int()` and `type()` |
| [`ex_13_Lambda_Exp/`](chapter_15_Python_PyTest/ex_13_Lambda_Exp/) | 90-92 | `lambda` vs `def`, lambdas with one, two and three parameters, a ternary inside a lambda, calling a lambda on the spot |
| [`ex_14_LIST_TUPLE/`](chapter_15_Python_PyTest/ex_14_LIST_TUPLE/) | 93-102 | lists: indexing, mixed types, changing items, `append`, `extend`, `insert`, `remove`, `pop`, `clear`, `copy`, `index`, `count`, nested lists, `max`/`min`/`sum`; tuples: immutability, one-item tuples, converting with `list()` and `tuple()`, `len`, `in`, looping over a tuple |
| [`ex_15_SET/`](chapter_15_Python_PyTest/ex_15_SET/) | 103-109 | sets: duplicates removed, `set()` from a list or tuple, the empty set, `add`, `remove`, union `\|`, intersection `&`, difference `-`, set comprehensions, `frozenset` |
| [`ex_16_Map_Filters/`](chapter_15_Python_PyTest/ex_16_Map_Filters/) | 110-115 | `map()` with a named function and with a lambda, `filter()` for even numbers, PASS results and non-empty strings |
| [`ex_17_Dict/`](chapter_15_Python_PyTest/ex_17_Dict/) | 116-120 | dictionaries: read, change and `del` by key, `.items()`, `in`, nested dicts, a list of dicts, `dict(zip(keys, values))`, comparing dicts |
| [`ex_18_OOPs_Python/01_Class_Python/`](chapter_15_Python_PyTest/ex_18_OOPs_Python/01_Class_Python/) | 121-122 | classes: attributes and methods, `self`, the four method shapes (args or not, return or not), building objects, object vs object reference |
| [`ex_18_OOPs_Python/02_Construtor/`](chapter_15_Python_PyTest/ex_18_OOPs_Python/02_Construtor/) | 123-130 | constructors: `__init__`, why a method needs `self`, default vs parameterized, the `TypeError` for missing arguments, `input()` inside `__init__`, a `Calc` class |
| [`ex_18_OOPs_Python/03_Instance_Variables/`](chapter_15_Python_PyTest/ex_18_OOPs_Python/03_Instance_Variables/) | 131 | global, class and local names side by side: `g`, `self.i` and `l` |
| [`ex_18_OOPs_Python/04_Encapsulation/`](chapter_15_Python_PyTest/ex_18_OOPs_Python/04_Encapsulation/) | 132-138 | public, `_protected` and `__private`, name mangling, credentials from `.env` with `python-dotenv`, private data and private methods behind public methods |
| [`ex_18_OOPs_Python/05_Inheritance/`](chapter_15_Python_PyTest/ex_18_OOPs_Python/05_Inheritance/) | 139-145 | single, multiple, multilevel, hierarchical and hybrid inheritance, method resolution order (MRO), a `BaseTest` whose `__init__` and `setup()` every test class reuses |
| [`ex_18_OOPs_Python/06_Polymorphism/`](chapter_15_Python_PyTest/ex_18_OOPs_Python/06_Polymorphism/) | 146-151 | overloading (the last `def` wins, default parameters instead), overriding `run()` in `LoginTest` and `APITest` |
| [`ex_18_OOPs_Python/07_Abstraction/`](chapter_15_Python_PyTest/ex_18_OOPs_Python/07_Abstraction/) | 152-156 | `ABC` and `@abstractmethod`, abstract classes with a constructor and with a shared concrete method, a `Car` built from `Engine` and `GearBox`, a test case that must implement browser and Excel steps |
| [`ex_18_OOPs_Python/08_Static_Keyword/`](chapter_15_Python_PyTest/ex_18_OOPs_Python/08_Static_Keyword/) | 157-158 | class attributes shared by every object, `@staticmethod`, calling utilities like `ExcelReader.readExcelFile()` without building an object |
| [`ex_18_OOPs_Python/09_Exceptions/`](chapter_15_Python_PyTest/ex_18_OOPs_Python/09_Exceptions/) | 159-173 | the common errors (`NameError`, `ZeroDivisionError`, `TypeError`, `ValueError`, `IndexError`, `SyntaxError`), `try`/`except`, one `except` per error, a tuple of errors, `finally`, catching `requests` errors, `raise`, a custom exception class, `FileNotFoundError` while reading `test.json` |
| [`ex_18_OOPs_Python/10_OS_Module/`](chapter_15_Python_PyTest/ex_18_OOPs_Python/10_OS_Module/) | 174-176 | `os.name`, `getcwd`, `listdir`, `remove`, `rename`, a make, write, check and clean up script, reading `TOKEN` with `os.getenv` |
| [`ex_18_OOPs_Python/11_Package/`](chapter_15_Python_PyTest/ex_18_OOPs_Python/11_Package/) | 177 | a `package/` folder with `__init__.py` and two modules, `from package import ...`, next to a plain `normal_dir/` |
| [`ex_18_OOPs_Python/12_PyTest/`](chapter_15_Python_PyTest/ex_18_OOPs_Python/12_PyTest/) | test_178-179 | `test_` files and functions, `assert`, a passing and a failing test, `@pytest.mark.reg`, plus [`PyTest.cheatSheet.md`](chapter_15_Python_PyTest/ex_18_OOPs_Python/12_PyTest/PyTest.cheatSheet.md) |
| [`ex_18_OOPs_Python/13_PIP/`](chapter_15_Python_PyTest/ex_18_OOPs_Python/13_PIP/) | image | pip vs uv: installing, virtual environments, `requirements.txt` vs `pyproject.toml` and `uv.lock` |

```mermaid
flowchart LR
    A["ex_01<br/>print, comments,<br/>sep and end"] --> B["ex_02<br/>keywords, identifiers,<br/>variables, type()"]
    B --> C["ex_03<br/>literals and<br/>comments"]
    C --> D["ex_04<br/>data types, input(),<br/>built-ins, strings"]
    D --> E["ex_05<br/>operators"]
    E --> F["ex_06<br/>if, elif, else"]
    F --> H["ex_07<br/>match-case"]
    H --> I["ex_08<br/>for and range()"]
    I --> J["ex_09<br/>while, break,<br/>continue, pass"]
    J --> K["ex_10<br/>functions, return,<br/>arguments, *args"]
    K --> L["ex_11<br/>scope: local,<br/>global, nested"]
    L --> M["ex_12<br/>decorators,<br/>type conversion"]
    M --> N["ex_13<br/>lambda"]
    N --> O["ex_14<br/>lists and tuples"]
    O --> P["ex_15<br/>sets, frozenset"]
    P --> Q["ex_16<br/>map and filter"]
    Q --> R["ex_17<br/>dictionaries"]
    R --> S["ex_18<br/>classes, constructors,<br/>encapsulation, inheritance,<br/>polymorphism, abstraction,<br/>static"]
    S --> T["ex_18<br/>exceptions, os module,<br/>packages"]
    T --> G["ex_18<br/>PyTest basics,<br/>pip and uv"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef pack fill:#8250df,stroke:#4a1f8f,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class A,B src
    class C,D ai
    class E,F,H gate
    class I,J pack
    class K,L ai
    class M,N pack
    class O,P,R gate
    class Q pack
    class S ai
    class T gate
    class G out
```

Three ideas from the scripts, with the output they really print:

```python
# 003_PrintCommand.py: sep joins the values, end replaces the newline
print("Hello", "World", "TheTestingAcademy", sep="*")   # Hello*World*TheTestingAcademy
print("*", "*", sep="-", end="\t")                      # *-*  then a tab, no newline
print("*", "*", sep="_")                                # *_*  on the same line

# 008_Dynamic_Tye.py: a name can point to any type; type() shows the current one
age = 98
print(type(age))        # <class 'int'>
age = "Pramod"
print(type(age))        # <class 'str'>

# 015_IQ.py: str + int is an error, convert first
# print("Hello" + 15)   # TypeError: can only concatenate str (not "int") to str
print("Hello" + str(15))  # Hello15
```

`013_MathIQ.py` ends with `"PRAMOD" + 10 + 20` on purpose, to show that `TypeError`.

#### Identifier rules

[`00_RULE.md`](chapter_15_Python_PyTest/ex_02_Keywords_Identifier/00_RULE.md) covers the
7 rules plus PEP 8 naming:
- Use only letters, digits and `_`, and never start with a digit.
- A name can't be a keyword, and names are case sensitive.
- There's no length limit, and `_` on its own is a valid name.
- Don't shadow built-ins such as `list`.
- Use `snake_case` for variables, `UPPER_SNAKE_CASE` for constants and `PascalCase` for classes.

**Q&A - why use this?**
- **Q: Why can `age` hold 98 and then "Pramod"?** A: Python is dynamically typed. A variable is just a name for the last value assigned, and `type()` tells you what it holds right now.
- **Q: How do I know if a name is allowed?** A: Letters, digits and underscore, not starting with a digit, and not a keyword. `keyword.iskeyword("class")` returns `True`, so `class_name` is the usual workaround.
- **Q: What's the gotcha?** A: Python never converts types for you in `+`. `"PRAMOD" + 10` raises `TypeError`, so convert with `str()` first. Naming a variable `list` also silently breaks `list()` for the rest of the file.

#### Literals and comments (ex_03)

**Concept:** A literal is a fixed value written straight into the code, like `20`, `"Pramod"`
or `True`. A comment is text Python skips: `#` for one line, and a triple-quoted block for
several lines.

**Why:** literals are how test data gets into a script, and comments are where you leave the
author, the intent, or switch code off while you debug.

```mermaid
flowchart LR
    L["A line of code"] --> H{"Starts with #?"}
    H -->|Yes| C1["Comment<br/>ignored"]
    H -->|No| T{"Bare triple-quoted<br/>string?"}
    T -->|Yes| C2["String literal<br/>built, then thrown away"]
    T -->|No| R["Runs<br/>age = 65"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class L src
    class H,T gate
    class C1,C2 ai
    class R out
```

```python
# 16_Literal.py: three literals, three types
age = 20          # int
name = "Pramod"   # str
b = True          # bool

# 18_MC.py: an end-of-line # comment, then a triple-quoted block Python skips
age = 65  # int
"""
This is multi comment
1. Author- Pramod Dutta
2. Information
3. Print the age of pramod
"""
print(age)        # 65
```

**Q&A - why use this?**
- **Q: When do I use `#` and when triple quotes?** A: `#` for a short note on its own line or at the end of one. Triple quotes for a block, like the author header in `18_MC.py`, or to switch off several lines at once, as `17_Multi_Commnet.py` does with `age = 65` and `print(type(age))`.
- **Q: Is a triple-quoted block really a comment?** A: Not quite. It is a string literal that nothing stores, so Python builds it and drops it. As the first line of a function it becomes the docstring that `help()` shows.
- **Q: What's the gotcha?** A: A triple-quoted block has to respect indentation. Put one at column 0 inside an `if` body and the next indented line raises `IndentationError: unexpected indent`. A `#` comment can sit at any indent.

#### Data types, input and built-ins (ex_04)

**Concept:** Every value has a type (`int`, `float`, `str`, `bool`, `complex`) and `type()`
tells you which one. `input()` reads what the user types, and built-in functions such as
`max()`, `min()`, `pow()`, `abs()` and `len()` ship with Python, no import needed. (The folder
name is short for Literals, Data Types, User Input, Built-in Functions.)

**Why:** test data arrives as text from users, files and APIs, so you have to know which type
you are holding and convert it before you do math with it.

```mermaid
flowchart LR
    U["User types 4 and 5"] --> I["input()<br/>always returns str"]
    I --> S["'4', '5'"]
    S --> C["int()"]
    C --> N["4, 5"]
    N --> OK["num1 + num2<br/>9"]
    S -.->|"skip int()"| X["'4' + '5'<br/>'45'"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    classDef bad fill:#cf222e,stroke:#82071e,color:#fff
    class U src
    class I,C gate
    class S,N ai
    class OK out
    class X bad
```

| Literal in `26_Literals.py` | Value | `type()` |
|---|---|---|
| `89` | 89 | `int` (base 10) |
| `0b1010` | 10 | `int` (binary, base 2) |
| `0o130` | 88 | `int` (octal, base 8) |
| `0x12c` | 300 | `int` (hex, base 16) |
| `3.14` | 3.14 | `float` |
| `"Pramod"` | Pramod | `str` |
| `True` | True | `bool` |
| `1 + 7j` | (1+7j) | `complex` |

```python
# 22_UI_IQ.py: input() gives a str, so convert before adding
num1 = int(input("Enter num 1 -> "))   # 4
num2 = int(input("Enter num 2 -> "))   # 5
print(num1 + num2)                     # 9 (without int() you get "45")

# 19.py and 20_Built.py: built-ins, no import needed
print(max(45, 65), min(45, 65))        # 65 45
print(pow(2, 3), abs(-10))             # 8 10

# 23_String.py: strings have methods
name = "Pramod"
print(len(name), name.upper())         # 6 PRAMOD

# 27_Literal._ESCAPE.py and 28_String.py: escape sequences, and raw strings that ignore them
print("Hello\tWorld")                  # Hello   World (a tab)
print("Hello\bWorld")                  # HellWorld in a terminal: \b steps back one char
print(r"C:\pramod\n.txt")              # C:\pramod\n.txt, the \n stays as text
```

Two practice tasks close the folder. Both files hold only the brief:
[`29_Task1.py`](chapter_15_Python_PyTest/ex_04_Literals_DT_UI_BF/29_Task1.py) (read 3 numbers,
print the sum, difference, product and quotient) and
[`30_Task.py`](chapter_15_Python_PyTest/ex_04_Literals_DT_UI_BF/30_Task.py) (read 2 numbers,
print quotient and remainder: 15 and 2 give 7 and 1). The `//` and `%` operators in ex_05
solve the second one.

**Q&A - why use this?**
- **Q: Why does adding two inputs give "45" instead of 9?** A: `input()` always returns a `str`, and `+` on strings joins them. Wrap each call in `int()`, as `22_UI_IQ.py` does.
- **Q: Single or double quotes?** A: No difference: `'C'` and `"C"` are both `<class 'str'>`, and Python has no separate char type. Use the other kind when the text contains a quote: `"it's"`.
- **Q: What's the gotcha?** A: Backslashes in Windows paths. In `"C:\pramod\n.txt"` the `\n` turns into a newline, so use a raw string `r"C:\pramod\n.txt"`. Conversion has limits too: `int("90")` works, `int("9.5")` raises `ValueError`.

#### Operators (ex_05)

**Concept:** Operators combine values. Python has arithmetic (`+ - * / // % **`), comparison
(`== != > < >= <=`), logical (`and or not`), assignment (`= += -= *=`), membership
(`in`, `not in`), and a one-line ternary: `a if condition else b`.

**Why:** every test assertion is an operator underneath: `actual == expected`,
`"Welcome" in title`, `status >= 200 and status < 300`.

```mermaid
flowchart LR
    V["Values<br/>a, b = 10, 3"] --> AR["Arithmetic<br/>+ - * / // % **"]
    V --> CO["Comparison<br/>== != > < >= <="]
    V --> ME["Membership<br/>in, not in"]
    AR --> NUM["A number<br/>13, 3, 1, 1000"]
    CO --> B["True or False"]
    ME --> B
    B --> LO["Logical<br/>and, or, not"]
    LO --> USE["if / ternary / assert"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class V src
    class AR,CO,ME,LO ai
    class NUM,B gate
    class USE out
```

With `a, b = 10, 3` (the commented block in `31_Arth_Op.py`):

| Expression | Result | What it does |
|---|---|---|
| `a + b`, `a - b`, `a * b` | 13, 7, 30 | add, subtract, multiply |
| `a / b` | 3.3333333333333335 | true division, always a `float` |
| `a // b` | 3 | floor division: the quotient |
| `a % b` | 1 | modulus: the remainder |
| `a ** b` | 1000 | power |

```python
# 35_IQ.py: / always gives a float, // drops the fraction
print(5 // 2)   # 2
print(5 / 2)    # 2.5

# 40.py: Python has no ++ or --, use augmented assignment
x = 5
x += 1          # 6
x -= 1          # 5
x *= 3          # 15

# 33_Logic_Op.py: and, or, not
a, b = 5, 10
print(a > 0 and b > 0)   # True
print(not (a > 0))       # False

# 41_TP.py: the ternary operator, an if-else on one line
x, y = 10, 20
print("x is greater than y" if x > y else "x is less than y")   # x is less than y

# 43_Memship.py: membership returns a bool
print('a' in 'apple')        # True
print('b' not in 'apple')    # True
```

**Q&A - why use this?**
- **Q: Where will I use these in tests?** A: In every assertion. `assert actual == expected`, `assert "Welcome" in page_title`, `assert status >= 200 and status < 300`: comparison, membership and logical operators, each producing the `True` or `False` that `assert` checks.
- **Q: Why doesn't `x++` work?** A: Python has no `++` or `--`, so write `x += 1` (`40.py`). `++x` is legal but is just two unary pluses, so it changes nothing.
- **Q: What's the gotcha?** A: `//` is the quotient and `%` is the remainder (the commented block in `31_Arth_Op.py` labels them the other way round). Also `math.sin(90)` in `43_Memship.py` prints 0.894, not 1, because `math` works in radians: use `math.sin(math.radians(90))`.

#### Conditions (ex_06)

**Concept:** `if`, `elif` and `else` run a block only when its condition is `True`. The
indentation (4 spaces) marks where the block ends, and an `if` can sit inside another `if`.

**Why:** tests branch too: skip on the wrong browser, take a path based on a status code, fail
when a value is out of range.

```mermaid
flowchart TD
    IN["num1, num2, num3<br/>int(input())"] --> A{"num1 >= num2<br/>and num1 >= num3?"}
    A -->|Yes| P1["print(num1)"]
    A -->|No| B{"num2 >= num3<br/>and num2 >= num1?"}
    B -->|Yes| P2["print(num2)"]
    B -->|No| P3["print(num3)"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class IN src
    class A,B gate
    class P1,P2,P3 out
```

```python
# 45_IfElseIfElse.py: a nested if, even or odd for non-negative numbers only
num = int(input("Enter a number").strip())   # 7

if num >= 0:
    if num % 2 == 0:
        print("Even")
    else:
        print("Odd")              # Odd
else:
    print("Negative Number!")

# 46.py: elif is checked only when every condition above it was False
num1 = int(input("Enter the num1\n"))   # 10
num2 = int(input("Enter the num2\n"))   # 12
num3 = int(input("Enter the num3\n"))   # 11

if num1 >= num2 and num1 >= num3:
    print(num1)
elif num2 >= num3 and num2 >= num1:
    print(num2)                   # 12
else:
    print(num3)
```

**Q&A - why use this?**
- **Q: When do I use `elif` and when a nested `if`?** A: `elif` when the branches are one list of alternatives, like the largest of three in `46.py`. Nest when the second question only makes sense after the first, like even or odd only for non-negative numbers in `45_IfElseIfElse.py`.
- **Q: Is there a shortcut for the largest of three?** A: Yes, the built-in `max(num1, num2, num3)` from ex_04. It is left commented out in `46.py` so you write the logic by hand first.
- **Q: What's the gotcha?** A: Ties. Swap `>=` for `>` in `46.py` and the inputs 5, 5, 1 print 1: neither 5 beats the other, so both checks fail and `else` prints `num3`. `>=` handles the tie.

#### Match-case (ex_07)

**Concept:** `match` compares one value against a list of `case` patterns and runs the first
one that fits. `|` joins alternatives, `_` catches everything else, and a pattern such as
`(x, 0)` can unpack a tuple into names. It needs Python 3.10 or newer.

**Why:** a long `if`/`elif` chain that checks one variable against fixed values (a day number,
an HTTP status code) reads better as a table of cases.

```mermaid
flowchart TD
    S["status = 900"] --> M{"match status"}
    M -->|"200 or 201"| OK["Request successful"]
    M -->|400| BR["Bad request"]
    M -->|401| UA["Unauthorized"]
    M -->|500| SE["Server error"]
    M -->|"_ anything else"| UN["Unknown status<br/>900 lands here"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    classDef bad fill:#cf222e,stroke:#82071e,color:#fff
    class S src
    class M gate
    class OK out
    class BR,UA,SE bad
    class UN ai
```

```python
# 48.py: one value against fixed cases, | means "or", _ catches the rest
status = 900

match status:
    case 200 | 201:
        print("Request successful")
    case 400:
        print("Bad request")
    case 401:
        print("Unauthorized")
    case 500:
        print("Server error")
    case _:
        print("Unknown status")     # Unknown status

# 49_Multiple.py: patterns can unpack a tuple, and x and y capture the values
point = (10, 20)

match point:
    case (0, 0):
        print("Origin")
    case (0, y):
        print("Y-axis:", y)         # (0, 7) would print Y-axis: 7
    case (x, 0):
        print("X-axis:", x)
    case (x, y):
        print("Point:", x, y)       # Point: 10 20
```

| | `if` / `elif` | `match` |
|---|---|---|
| Best for | ranges and mixed conditions (`age >= 21`, `a and b`) | one value against fixed values or shapes |
| "Either of" | `day == 6 or day == 7` | `case 6 \| 7:` (`47.py`) |
| Default branch | `else:` | `case _:` |
| Unpacking | by hand: `point[0]`, `point[1]` | in the pattern: `case (x, y):` |
| Python version | any | 3.10+ |

**Q&A - why use this?**
- **Q: When do I reach for `match` instead of `if`/`elif`?** A: When one variable is compared with fixed values, like the day number in `47.py` or the status code in `48.py`. For a range such as `age >= 21`, stay with `if`, or add a guard to the case: `case n if n >= 21:`.
- **Q: What does `case _:` do?** A: It is the wildcard: it matches anything, so it plays the part of `else`. Python checks cases from top to bottom and stops at the first match, so `_` goes last.
- **Q: What's the gotcha?** A: A bare name in a case captures, it does not compare. `case code:` matches every value and stores it in `code`, and if other cases follow, Python refuses to run: `SyntaxError: name capture 'code' makes remaining patterns unreachable`. To compare with a constant, write the literal (`case 200:`) or a dotted name (`case HTTPStatus.OK:`).

#### For loops and range() (ex_08)

**Concept:** A `for` loop runs its block once for each item in a sequence.
`range(start, stop, step)` makes a sequence of numbers: it begins at `start`, stops before
`stop`, and moves by `step`.

**Why:** testing is full of "do this N times": run test cases 1 to 5, try every browser, feed
every row of test data.

```mermaid
flowchart LR
    R["range(1, 6, 2)"] --> N{"Next value<br/>below 6?"}
    N -->|"Yes: i = 1, 3, 5"| B["print(i)"]
    B -->|"i + 2"| N
    N -->|"No: 7 is not below 6"| E["Loop ends"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class R src
    class N gate
    class B ai
    class E out
```

| Call | Values | Where |
|---|---|---|
| `range(10)` | 0 to 9 | `53_For_Negative.py`, prints "Hello World!" 10 times |
| `range(0, 10, 1)` | 0 to 9 | `51_Loop.py`, the same with every argument spelled out |
| `range(3, 5)` | 3, 4 | `51_For_Variants.py` |
| `range(1, 6, 2)` | 1, 3, 5 | `50_Loop.py` |
| `range(10, 1, -1)` | 10 down to 2 | `53_For_Negative.py`, commented out |
| `range(1, 10, -1)` | nothing | `53_For_Negative.py`, commented out |

```python
# 50_Loop.py: start at 1, stop before 6, step 2
for i in range(1, 6, 2):
    print(i)            # 1, 3, 5

# 51_For_Variants.py: the stop value is never included
for i in range(3, 5):
    print(i)            # 3, 4

# 53_For_Negative.py: count down with a negative step
for i in range(10, 1, -1):
    print(i)            # 10, 9, ... 2

# 54_Test.py: the tester's loop
for test_id in range(1, 6):
    print("Running the test case : ", test_id)   # Running the test case :  1 ... 5
```

**Q&A - why use this?**
- **Q: When do I use `for` and when `while`?** A: `for` when you know what to loop over: a count, a list, the rows of a file. `while` when you loop until something changes and can't know the number of rounds up front (ex_09).
- **Q: Why does `range(1, 6)` stop at 5?** A: The stop value is excluded, so `range(1, 6)` has exactly 6 - 1 = 5 values. That is what the "end-1" comment in `50_Loop.py` means.
- **Q: What's the gotcha?** A: The step direction. `range(1, 10, -1)` is empty, because you can't count down from 1 to 10, so the body never runs and you get no error either. To count down, start high: `range(10, 1, -1)`.

#### While, break, continue and pass (ex_09)

**Concept:** A `while` loop repeats as long as its condition is `True`. Inside any loop,
`break` leaves the loop, `continue` jumps to the next round, `pass` does nothing (a
placeholder), and the loop's `else` block runs only when the loop ends without `break`.

**Why:** you don't always know the count up front: retry until a page loads, poll until a job
finishes, stop at the first failure.

```mermaid
flowchart TD
    C{"Condition True?<br/>count < 5"} -->|Yes| BODY["Loop body"]
    BODY --> K{"Which keyword?"}
    K -->|continue| C
    K -->|break| OUT["Leave the loop<br/>skip else"]
    K -->|"none or pass"| UPD["count = count + 1"]
    UPD --> C
    C -->|No| ELSE["else block<br/>runs only without break"]
    ELSE --> AFTER["Code after the loop"]
    OUT --> AFTER

    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    classDef bad fill:#cf222e,stroke:#82071e,color:#fff
    class C,K gate
    class BODY,UPD,ELSE ai
    class OUT bad
    class AFTER out
```

Despite the folder name, most of these scripts use `for`: `break`, `continue`, `pass` and
`else` work the same way in both loops.

| Keyword | What it does | File | Output |
|---|---|---|---|
| `break` | leaves the loop now | `58_IQ.py`, stop at 3 | 1 2 |
| `continue` | skips the rest of this round | `59_IQ_Continue.py`, skip 3 | 1 2 4 5 |
| `pass` | nothing, it only fills a block | `62_Pass.py`, print only 5 or 6 | 5 6 |
| loop `else` | runs when no `break` happened | `61_Misc.py`, look for 5 in `[2, 4, 6]` | 5 not found |

```python
# 55_While.py: the condition is checked before every round
count = 0
while count < 5:
    print("Count is ", count)    # Count is  0 ... Count is  4
    count = count + 1            # remove this line and the loop never ends

# 58_IQ.py and 59_IQ_Continue.py: break stops, continue skips
for i in range(1, 6):
    if i == 3:
        break
    print(i)                     # 1, 2

for i in range(1, 6):
    if i == 3:
        continue
    print(i)                     # 1, 2, 4, 5

# 61_Misc.py: the loop's else runs only when no break happened
for number in [2, 4, 6]:
    if number == 5:
        break
else:
    print("5 not found")         # 5 not found
```

The rest of the folder: `60_Loop.py` nests one `for` inside another (2 x 3 = 6 pairs, the
shape of browsers x test cases), `63_Even.py` prints the even numbers from 0 to 100 with `%`,
and `64_Continue.py` prints the odd numbers below 10 by skipping the even ones with `continue`.

**Q&A - why use this?**
- **Q: When do I need `while` instead of `for`?** A: When the number of rounds depends on something that changes inside the loop: retry until a page loads, poll until a job is done. `56_Whioe.py` runs test ids 0 to 9 with `while` only to show the pattern; a `for` over `range(10)` is shorter.
- **Q: Why would I ever write `pass`?** A: Python needs at least one statement in every block. `pass` fills an `else`, a function or a class you haven't written yet, as in `62_Pass.py`, without changing what the code does.
- **Q: What's the gotcha?** A: The infinite loop. If nothing in the body changes the condition (drop `count = count + 1` from `55_While.py`), `while` never stops; press Ctrl+C. And the loop `else` does not mean "the loop didn't run": it runs whenever the loop ends without `break`, even over an empty list.

#### Functions (ex_10)

**Concept:** A function is a named, reusable block of code: you define it once with `def` and
call it as often as you like. Parameters are the names in the `def` line, arguments are the
values you pass in the call, and `return` sends a result back to the caller.

**Why:** tests repeat the same steps (log in, build a payload, check a response), and a
function keeps each step in one place, so one fix lands everywhere.

`65_Fn.py` makes the split: `print()` and `input()` are functions too, built into Python;
everything you write with `def` is user-defined. `76.AllFn.py` walks through all four types
in one file.

```mermaid
flowchart TD
    Q1{"Takes input?<br/>parameters"} -->|No| Q2{"Gives a value back?<br/>return"}
    Q1 -->|Yes| Q3{"Gives a value back?<br/>return"}
    Q2 -->|No| T1["Type 1: greet()<br/>68_Type1.py prints Hello"]
    Q2 -->|Yes| T2["Type 2: msg = greet()<br/>69_Type2.py returns 'Hi'"]
    Q3 -->|No| T3["Type 3: sum_of_two(4, 5)<br/>70_Type3.py prints 4 5"]
    Q3 -->|Yes| T4["Type 4: result = sum_of_two(4, 5)<br/>71_Type4.py returns 9"]

    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class Q1,Q2,Q3 gate
    class T1,T3 ai
    class T2,T4 out
```

| Way to pass arguments | Definition | Call | Output | File |
|---|---|---|---|---|
| Positional | `def greet(name)` | `greet("pramod")` | Hi pramod | `67_Arg_Para.Fn.py` |
| Default | `def greet_with_default_param(name="QA")` | `greet_with_default_param()` | Hi, QA | `72_Default.Fn.py` |
| Keyword | `def display_information(name, role)` | `display_information(role="QA3", name="Pramod3")` | Name : Pramod3, role is QA3 | `74_Fn_Keyword_Arg.py` |
| Any number (`*args`) | `def make_pizza(*toppings)` | `make_pizza("tomato")` | ('tomato',) | `79_Ex.py` |
| From user input | `def say_your_name(name)` | `say_your_name(user_input)` | Hi, Pramod | `75_UI.Fn.py` |

```python
# 71_Type4.py: parameters in, a value out
def sum_of_two(a, b):
    return a + b

result = sum_of_two(4, 5)
print(result)                         # 9

# 77_IQ.py: defaults fill whatever the call leaves out
def sum_three(a=1, b=1, c=1):
    return a + b + c

print(sum_three())                    # 3
print(sum_three(1, 2))                # 4
print(sum_three(b=67, a=10, c=45))    # 122, keyword order doesn't matter

# 73_Fn_Mul_Returb.py: return several values, unpack them in one line
def math_operations(a, b):
    return a + b, a - b, a * b

sum_result, diff_result, mul_result = math_operations(3, 4)   # 7, -1, 12

# 78_Infinite_Arg.py and 79_Ex.py: *args packs any number of arguments into a tuple
def make_pizza(*toppings):
    print(toppings)

make_pizza("cheese", "corn")          # ('cheese', 'corn')
make_pizza("tomato")                  # ('tomato',)
```

**Q&A - why use this?**
- **Q: Parameter or argument, which is which?** A: The parameter is the name in the `def` line (`name` in `def greet(name)`), the argument is the value in the call (`"pramod"` in `greet("pramod")`). `67_Arg_Para.Fn.py` also passes `3.14`: Python doesn't check types, the function takes whatever you send.
- **Q: When do I `return` instead of `print`?** A: `print` shows a value and throws it away. `return` hands it back so the caller can store, compare or assert on it. Test helpers almost always return: `assert sum_of_two(4, 5) == 9` only works because Type 4 returns.
- **Q: What's the gotcha?** A: A function without `return` gives back `None`. In `79_Ex.py`, `pramod = make_pizza("cheese", "corn")` prints the tuple, but `pramod` itself is `None`. The order rules are strict too: in a call, keyword arguments come after positional ones (`f(a=1, 2)` is a `SyntaxError`), and in a `def`, parameters with defaults come after those without.

#### Scope: local, global and nested (ex_11)

**Concept:** Scope decides where a name can be seen. A variable created inside a function is
local and disappears when the function returns. One created at the top of the file is global,
so every function can read it. A nested function can read the variables of the function
around it.

**Why:** scope stops one function's temporary variables from clobbering another's, which is
what lets every function have its own `result` or `count`.

When Python meets a name, it searches four places in order and uses the first hit (the LEGB
rule):

```mermaid
flowchart LR
    L["Local<br/>the current function"] -->|not found| E["Enclosing<br/>the outer function"]
    E -->|not found| G["Global<br/>top of the file"]
    G -->|not found| B["Built-in<br/>print, len, max"]
    B -->|not found| X["NameError"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef pack fill:#8250df,stroke:#4a1f8f,color:#fff
    classDef bad fill:#cf222e,stroke:#82071e,color:#fff
    class L ai
    class E pack
    class G gate
    class B src
    class X bad
```

`81_ScopreFn.py` puts it as an analogy: `public_toilet` is global, so both `home()` and
`stranger()` can use it, while `private_toilet` is local to `home()`, so `stranger()` can't.
The file only defines the two functions; add `home()` and `stranger()` calls at the bottom to
see the output.

```python
# 80_Fn.py: globals are readable inside a function, locals stay inside it
pb_global_b = 12

def my_function():
    pb_a = 10
    print(pb_a)          # 10
    print(pb_global_b)   # 12

print(pb_global_b)       # 12
# print(pb_a)            # NameError: name 'pb_a' is not defined
my_function()

# 82_Nested_Fn.py: an inner function reads the enclosing scope, unless it shadows the name
def outer_function():
    var1 = 30

    def inner_function():
        print(var1)      # 30, found in outer_function

    def inner_function2():
        var1 = 100       # a new local var1; outer's var1 is still 30
        print(var1)      # 100

    inner_function()
    inner_function2()

outer_function()
```

| Inside a function you... | A global name | An enclosing function's name |
|---|---|---|
| read it | works | works |
| assign to it | creates a new local, the outer one is untouched | creates a new local, the outer one is untouched |
| assign and change the outer one | declare `global count` first | declare `nonlocal n` first |

**Q&A - why use this?**
- **Q: Why can a function read a global but not change it?** A: Reading searches outward through LEGB. Assigning creates a local in the current function instead, so the global stays as it was. To change the global, declare `global count` first; for the enclosing function's variable, use `nonlocal`.
- **Q: Should I use globals in test code?** A: For read-only constants such as `BASE_URL`, yes. Shared values that tests change make the result depend on run order. Pass values in as arguments and return results instead; PyTest fixtures, coming next, do that for you.
- **Q: What's the gotcha?** A: `UnboundLocalError`. With `count = 0` at the top of the file, `def bump(): count = count + 1` fails with `cannot access local variable 'count' where it is not associated with a value`. The assignment makes `count` local for the whole function, so the read on the right finds nothing yet. Add `global count`, or better, pass the value in and return it.

#### Decorators (ex_12)

**Concept:** A decorator is a function that takes another function and hands back a new one,
`wrapper`, which runs extra steps before and after the original. Writing `@before_after_ui_test`
above `def test_ui()` is short for `test_ui = before_after_ui_test(test_ui)`.

**Why:** the same setup and teardown (start the browser, log, time the test, quit) surrounds
every test, and a decorator writes it once instead of calling `start()` and `end()` by hand
around each test, the way `86_No_Decp.py` does.

```mermaid
flowchart LR
    D["@before_after_ui_test<br/>def test_ui()"] -->|"test_ui = before_after_ui_test(test_ui)"| W["test_ui now<br/>points to wrapper"]
    W -->|"test_ui()"| B["Before the TC<br/>code execute!"]
    B --> F["func()<br/>the original test_ui"]
    F --> A["After the TC Done"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef pack fill:#8250df,stroke:#4a1f8f,color:#fff
    class D src
    class W gate
    class B,A pack
    class F ai
```

| File | Shows | Output |
|---|---|---|
| `83_Deco.py` | a plain function, before any decorator | Hi |
| `86_No_Decp.py` | the problem: `start()`, `test_ui()` and `end()` called by hand | 5 lines, the test in the middle |
| `84_Deco_Imp.py` | `@add_security` puts on the helmet before `drive_ola_scooter()` and takes it off after | 5 lines, the ride in the middle |
| `85_Dec_New.py` | the same pattern around a UI test | Before the TC code execute! / Hi, I am testing a UI Test / After the TC Done |
| `87_Time_Log.py` | `@time_decorator` stacked on `@print_logs` | Total Time Take by Func ->  2.005... (the `time.sleep(2)` plus the logging) |
| `88_Multip_Decor.py` | two decorators on one function | Decorator 1 / Decorator 2 / Hello! |

```python
# 85_Dec_New.py: the wrapper runs extra steps around the test
def before_after_ui_test(func):
    def wrapper():
        print("Before the TC code execute!")
        func()
        print("After the TC Done")
    return wrapper          # the function itself: no (), and not inside wrapper

@before_after_ui_test       # same as: test_ui = before_after_ui_test(test_ui)
def test_ui():
    print("Hi, I am testing a UI Test")
test_ui()                   # Before the TC code execute! / Hi, I am testing a UI Test / After the TC Done

# 88_Multip_Decor.py: stacked decorators, the top one is the outer wrapper
def decorator1(func):
    def wrapper():
        print("Decorator 1")
        func()
    return wrapper
def decorator2(func):
    def wrapper():
        print("Decorator 2")
        func()
    return wrapper

@decorator1
@decorator2
def say_hello():
    print("Hello!")
say_hello()                 # Decorator 1 / Decorator 2 / Hello!
```

[`Decorators as Gift Wrap.pdf`](chapter_15_Python_PyTest/ex_12_Decorator_TypeConversion/Decorators%20as%20Gift%20Wrap.pdf)
tells the same story as a picture book: the function is the gift, the decorator is the wrapping.

**Q&A - why use this?**
- **Q: When do I reach for a decorator?** A: When the same steps wrap many functions: open and close a browser, log the start and end, time a test, retry a flaky call. PyTest is full of them: `@pytest.fixture` and `@pytest.mark.smoke` are decorators.
- **Q: In what order do stacked decorators run?** A: Top to bottom. Python applies them bottom-up (`say_hello = decorator1(decorator2(say_hello))`), so the top one is the outermost wrapper and prints first. In `87_Time_Log.py` that is why the timer also counts the logging around the test.
- **Q: What's the gotcha?** A: `return wrapper` belongs to the outer function, with no parentheses. Indent it into `wrapper` and the decorator returns `None`, so `test_ui()` fails with `TypeError: 'NoneType' object is not callable`; write `return wrapper()` and the test runs once while it is being decorated. Also, these wrappers take no arguments: decorate `def test_login(user)` and the call fails with `TypeError: before_after_ui_test.<locals>.wrapper() takes 0 positional arguments but 1 was given`. Real decorators use `def wrapper(*args, **kwargs)` and `@functools.wraps(func)`.

#### Type conversion (ex_12)

**Concept:** Type conversion turns a value of one type into another: `int("10")` gives the
number 10, `str(10)` gives the text `'10'`. `89_TypeConversion.py` shows `type()` before and
after, and lists the converters: `int()`, `str()`, `float()`, `bool()`, `list()`, `tuple()`,
`set()`, `dict()` and `complex()`.

**Why:** `input()`, CSV files, environment variables and command-line arguments all hand you
text, so you convert before you do math or compare with a number.

```mermaid
flowchart LR
    S["'10'<br/>str"] -->|"int()"| I["10<br/>int"]
    S -->|"float()"| F["10.0<br/>float"]
    I -->|"str()"| S
    S -->|"bool()"| B["True<br/>any non-empty text"]
    T["'3.7'<br/>str"] -->|"int()"| X["ValueError"]
    T -->|"float() then int()"| I3["3"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    classDef bad fill:#cf222e,stroke:#82071e,color:#fff
    class S,T src
    class I,F,I3 ai
    class B gate
    class X bad
```

| Call | Result | Why |
|---|---|---|
| `int("10")` | `10` | text that looks like a whole number |
| `int(3.9)` | `3` | `int()` chops the decimals, it never rounds; `round(3.9)` is 4 |
| `int("3.7")` | `ValueError: invalid literal for int() with base 10: '3.7'` | go through float first: `int(float("3.7"))` is 3 |
| `float("10")` | `10.0` | |
| `str(10)` | `'10'` | anything can become text |
| `bool("")`, `bool(0)` | `False` | empty and zero are False |
| `bool("False")` | `True` | any non-empty text is True |
| `list("abc")` | `['a', 'b', 'c']` | text splits into characters |
| `tuple([1, 2, 3])` | `(1, 2, 3)` | |
| `set([1, 1, 2, 2])` | `{1, 2}` | duplicates drop out |
| `dict([("a", 1), ("b", 2)])` | `{'a': 1, 'b': 2}` | pairs become key: value |
| `complex(2, 3)` | `(2+3j)` | |

```python
# 89_TypeConversion.py: same name, new type
a = "10"
print(type(a))          # <class 'str'>
a = int(a)
print(type(a))          # <class 'int'>

# implicit vs explicit: Python mixes numbers for you, never text and numbers
print(10 + 2.5)         # 12.5, the 10 becomes 10.0 on its own
# print("10" + 5)       # TypeError: can only concatenate str (not "int") to str
print(int("10") + 5)    # 15

# the tester's version: every value from a CSV file is text
row = {"qty": "5"}
print(row["qty"] == 5)  # False, no error, the assert just fails
assert int(row["qty"]) == 5
```

**Q&A - why use this?**
- **Q: When do I convert?** A: Whenever a value comes from outside your code. `input()`, CSV files, `os.environ` and `sys.argv` always give a `str`, so convert before math or comparison.
- **Q: Implicit or explicit, what's the difference?** A: Implicit is Python converting for you, and it only does that between numbers: `10 + 2.5` turns 10 into 10.0. Explicit is you calling `int()`, `str()` and friends. Python never converts between text and numbers by itself.
- **Q: What's the gotcha?** A: Comparing text with a number doesn't crash: `"5" == 5` is just `False`, so the assert fails with no hint about types. And `bool("False")` is `True`, because `bool()` only asks whether the value is empty.

#### Lambda expressions (ex_13)

**Concept:** A lambda is a one-line function without a name: `lambda num: num*3` does the same
job as `def triple_number(num): return num*3`. The parameters go before the colon, and the one
expression after it is the return value.

**Why:** some functions are too small to deserve a `def`, mostly when you hand a function to
another one, like the `key` for `sorted()` or the rule for `filter()`.

```mermaid
flowchart LR
    D["def triple_number(num):<br/>return num*3"] -->|"same job"| L["lambda num: num*3"]
    L --> P["num<br/>parameters before the colon"]
    L --> E["num*3<br/>one expression, returned"]
    L --> U["sorted(key=...)<br/>filter(), map()"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class D src
    class L gate
    class P,E ai
    class U out
```

| File | Lambda | Call | Output |
|---|---|---|---|
| `90_Lambda.py` | `lambda num: num*3` | `result(3)` | 9 |
| `91_Ex.py` | `lambda a, b: a * b` | `mul_l(3, 4)` | 12 |
| `91_Ex.py` | `lambda a, b, c: a + b + c` | `op_f(3, 4, 5)` | 12 |
| `92_UI_Lambda.py` | `lambda num: "Even" if num % 2 == 0 else "Odd"` | you type 7 | Odd |
| `92_UI_Lambda.py` | `lambda: math.pow(int(input(...)), 2)` | you type 3 | 9.0 |

```python
# 90_Lambda.py: the same function, written two ways
def triple_number(num):
    return num*3

result = lambda num: num*3
print(triple_number(3), result(3))                          # 9 9

# 92_UI_Lambda.py: a ternary inside a lambda, and a lambda called on the spot
check_even_odd_f = lambda num: "Even" if num % 2 == 0 else "Odd"
print(check_even_odd_f(7))                                  # Odd
print((lambda num: "Even" if num % 2 == 0 else "Odd")(8))   # Even

# where lambdas earn their place: as an argument to another function
tests = [{"id": "TC2", "priority": 3}, {"id": "TC1", "priority": 1}, {"id": "TC3", "priority": 2}]
ordered = sorted(tests, key=lambda t: t["priority"])
print([t["id"] for t in ordered])                           # ['TC1', 'TC3', 'TC2']
print(list(filter(lambda n: n % 2 == 0, [1, 2, 3, 4])))     # [2, 4]
```

**Q&A - why use this?**
- **Q: When do I use a lambda instead of `def`?** A: When the function is one expression and you pass it straight to another function: `sorted(key=...)`, `filter()`, `map()`. If you give it a name and reuse it, as `90_Lambda.py` does to compare the two styles, a `def` is clearer, and PEP 8 says the same.
- **Q: What can go inside a lambda?** A: Exactly one expression, which is also the return value. A ternary fits (`"Even" if num % 2 == 0 else "Odd"`), but assignments, loops, `return` and several statements don't.
- **Q: What's the gotcha?** A: `math.pow()` always returns a float, so `92_UI_Lambda.py` prints 9.0 for 3, not 9; use `num ** 2` to keep an int. And an `input()` prompt with no trailing space or `\n` runs into the answer, which is why its output reads `Enter the numberOdd`.

#### Lists (ex_14)

**Concept:** A list is an ordered collection you can change, written in square brackets:
`[1, 2, 3]`, or mixed like `[1, True, "Pramod", 12.34]` in `93_List.py`. Every item has an
index that starts at 0, and list methods add, remove, find and reorder items in place.

**Why:** test data comes in groups (test ids, URLs, CSV rows, the items expected in a cart),
and a list keeps them in order and lets you loop over them.

```mermaid
flowchart LR
    L["my_list = [1, 2, 3]<br/>index 0, 1, 2"] --> ADD["Add<br/>append, extend, insert"]
    L --> REM["Take out<br/>remove, pop, clear"]
    L --> FIND["Find<br/>index, count, in"]
    L --> ORD["Reorder<br/>sort, reverse"]
    L --> CP["Copy<br/>copy()"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef pack fill:#8250df,stroke:#4a1f8f,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    classDef bad fill:#cf222e,stroke:#82071e,color:#fff
    class L src
    class ADD out
    class REM bad
    class FIND ai
    class ORD gate
    class CP pack
```

| Method | Example from the files | Result | Gives back |
|---|---|---|---|
| `append(x)` | `my_list.append(4)` | `[1, 2, 3, 4]` | `None` |
| `extend(xs)` | `my_list.extend([7, 8, 10, 9])` | `[1, 2, 3, 4, 5, 7, 8, 10, 9]` | `None` |
| `insert(i, x)` | `my_list.insert(1, "Dutta")` | `[1, 'Dutta', 2, ...]`, length 10 | `None` |
| `remove(x)` | `my_list.remove("Amit")` | the first `'Amit'` is gone | `None` |
| `pop()`, `pop(i)` | `squares.pop()`, then `squares.pop(1)` | removes 25, then 4 | the item |
| `clear()` | `squares.clear()` | `[]` | `None` |
| `copy()` | `my_copy_list = my_list.copy()` | a separate list | the new list |
| `index(x)` | `numbers.index(20)` | `1`, the first match | a number |
| `count(x)` | `numbers.count(20)` | `2` | a number |

`sort()` and `reverse()` work the same way: they change the list in place and give back `None`.

```python
# 95_List_All_Fn.py: append adds one item, extend adds each item of a list
my_list = [1, 2, 3]
my_list.append(4)
my_list.append(5)
my_list.extend([7, 8, 10, 9])
print(my_list)                  # [1, 2, 3, 4, 5, 7, 8, 10, 9]
my_list.insert(1, "Dutta")
print(len(my_list))             # 10

# copy() builds a second list, so changing the copy leaves the original alone
my_copy_list = my_list.copy()
my_copy_list.remove("Dutta")
print(my_list)                  # [1, 'Dutta', 2, 3, 4, 5, 7, 8, 10, 9]
print(my_copy_list)             # [1, 2, 3, 4, 5, 7, 8, 10, 9]

# 96_List_Ex.py: pop() hands back what it removes
squares = [1, 4, 9, 16, 25]
print(squares.pop())            # 25
print(squares.pop(1))           # 4
print(squares)                  # [1, 9, 16]

# 97_IQ.py: find, count, a nested list, and the number built-ins
numbers = [10, 20, 30, 20, 40]
print(numbers.index(20), numbers.count(20))       # 1 2
matrix = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
print(matrix[1][2])                               # 6: row 1, then column 2
print(max(numbers), min(numbers), sum(numbers))   # 40 10 120
```

**Q&A - why use this?**
- **Q: `append` or `extend`?** A: `append` adds its argument as one item, `extend` adds each item inside it. `[1, 2, 3].append([7, 8])` gives `[1, 2, 3, [7, 8]]` (length 4), while `extend([7, 8])` gives `[1, 2, 3, 7, 8]` (length 5). The comment in `95_List_All_Fn.py` says extend appends a new list, but it really unpacks it.
- **Q: Why `copy()` instead of `b = my_list`?** A: `=` only adds a second name for the same list, so `b.append(4)` changes `my_list` too. `copy()` builds a separate list, which is why removing `"Dutta"` from `my_copy_list` leaves `my_list` alone.
- **Q: What's the gotcha?** A: Methods that change the list give back `None` (only `pop()` returns something), so `x = my_list.append(4)` leaves `x` as `None`. Indexes stop at `len - 1`: `my_list[6]` in `93_List.py` raises `IndexError: list index out of range`. And despite the comment in `94_List_IQ.py`, `range()` gives a `range` object, not a list: `list(range(1, 5))` is `[1, 2, 3, 4]`.

#### Tuples (ex_14)

**Concept:** A tuple is like a list in round brackets, `(1, 2, 3)`, except it can't change once
it's made: no assigning, appending or removing. A one-item tuple needs a trailing comma: `(3,)`.

**Why:** values that must stay fixed for the whole run, like the base URLs in
`100_LIST_TUPle.py`, are safer in a tuple, because code that tries to change one fails loudly.

```mermaid
flowchart LR
    T["API_URLSs<br/>tuple, fixed"] -->|"list(t)"| L["list<br/>can change"]
    L -->|"tuple(l)"| T
    T -.->|"t[0] = 12"| X["TypeError: 'tuple' object<br/>does not support item assignment"]

    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef bad fill:#cf222e,stroke:#82071e,color:#fff
    class T gate
    class L ai
    class X bad
```

| | List | Tuple |
|---|---|---|
| Brackets | `[1, 2, 3]` | `(1, 2, 3)` |
| Change an item | `my_list[0] = "Pramod"` works (`94_List_IQ.py`) | `my_tuple[0] = 12` raises `TypeError` (`98_Tuple.py`) |
| Methods | 11, from `append` to `sort` | 2: `count` and `index` |
| One item | `[3]` | `(3,)`; `(3)` is just the int 3 |
| Empty | `list()` or `[]` | `tuple()` or `()` |
| Use for | data that grows or changes | fixed values: URLs, browser names, expected rows |

```python
# 98_Tuple.py: a tuple can't change (the file stops at this line on purpose)
my_tuple = (1, 2, 3)
# my_tuple[0] = 12    # TypeError: 'tuple' object does not support item assignment

# 99_Mix_Tuple.py: mixed types, and the comma that makes a one-item tuple
info = ("Pramod", 34, True, 9.8)
single = (3,)
print(type(single))   # <class 'tuple'>; without the comma, (3) is an int

# 100_LIST_TUPle.py: fixed URLs in a tuple, converted to a list when you need to edit
API_URLSs = ("https://sdet.live/python0x", "https://awesomeqa.com", "https://thetestingacademy.com")
print(API_URLSs[0])   # https://sdet.live/python0x

# 101_Tuple.py repeats this conversion on its own
my_tuple = ("tta.com", "sdet.live")
my_api_list = list(my_tuple)
my_api_list.append("awesomeqa.com")
print(my_api_list)    # ['tta.com', 'sdet.live', 'awesomeqa.com']
print(tuple(), list())  # () []

# 102_Example.py: len, in and for work on a tuple just like on a list
cities = ("London", "Paris", "Los Angeles", "Tokyo")
print(len(cities), "Paris" in cities, "New Delhi" in cities)   # 4 True False
ENV_API_URLS = tuple(["abc.com/get", "xyz.com/post", "qwe.com/put"])
for c in ("red", "green", "blue"):
    print(c)          # red, green, blue, one per line
```

**Q&A - why use this?**
- **Q: When do I pick a tuple over a list?** A: When the values are fixed for the whole run: base URLs, supported browsers, a row of expected data. A tuple says "don't change this", and Python enforces it.
- **Q: How do I change a tuple if I really have to?** A: Convert it: `list(my_tuple)` gives a list you can edit, as `100_LIST_TUPle.py` does, and `tuple(my_list)` turns it back.
- **Q: What's the gotcha?** A: `(3)` is not a tuple, it's the int 3 in brackets; the comma makes the tuple: `(3,)`. And `98_Tuple.py` never reaches its second `print`, because the assignment raises `TypeError: 'tuple' object does not support item assignment` first.

#### Sets and frozensets (ex_15)

**Concept:** A set is an unordered collection of unique items in curly braces: `{1, 2, 3, 3}`
prints `{1, 2, 3}`. It has no index, so instead of asking "what's at position 0?" you ask "is
this in it?" and combine sets with each other. A `frozenset` is a set that can't change.

**Why:** removing duplicates and comparing two groups (the tests you expected vs the tests that
ran, the browsers required vs the browsers covered) are one line each with a set.

```mermaid
flowchart LR
    A["a = {1, 2, 3}"] & B["b = {3, 4, 5}"] --> U["union<br/>everything in either<br/>{1, 2, 3, 4, 5}"]
    A & B --> I["intersection<br/>only what's in both<br/>{3}"]
    A & B --> D["difference a - b<br/>in a, not in b<br/>{1, 2}"]
    A & B --> S["symmetric difference<br/>in one, not both<br/>{1, 2, 4, 5}"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef pack fill:#8250df,stroke:#4a1f8f,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class A,B src
    class U out
    class I ai
    class D gate
    class S pack
```

| Operation | Operator | Method | `a = {1, 2, 3}`, `b = {3, 4, 5}` |
|---|---|---|---|
| Union | `a \| b` | `a.union(b)` | `{1, 2, 3, 4, 5}` |
| Intersection | `a & b` | `a.intersection(b)` | `{3}` |
| Difference | `a - b` | `a.difference(b)` | `{1, 2}` |
| Symmetric difference (not in the files yet) | `a ^ b` | `a.symmetric_difference(b)` | `{1, 2, 4, 5}` |

```python
# 103_SET.py and 104_SET.py: duplicates vanish, set() dedupes a list
print({1, 2, 3, 3})                    # {1, 2, 3}
print(set([45.2, 33, 33, 45, 21]))     # {33, 21, 45, 45.2}: no promised order

# 105_IQ.py: an empty set needs set(); add() and remove() change it in place
empty = set()
print(type(empty))                     # <class 'set'>; {} would be a dict
mixed = {1, "QA", True, 3.5}
print(len(mixed))                      # 3: True == 1, so True counts as a duplicate
mixed.add(10)
mixed.remove(10)

# 106_SET_UNION_Intersection.py: combine two sets
a = {1, 2, 3}
b = {3, 4, 5}
print(a | b, a & b, a - b)             # {1, 2, 3, 4, 5} {3} {1, 2}

# 108_IQ.py: a set comprehension
print({x ** 2 for x in range(5)})      # {0, 1, 4, 9, 16}

# 109_FrozenSET.py: a set that can't change
fset = frozenset([1, 2, 3, 3])
print(fset)                            # frozenset({1, 2, 3})
# fset.add(4)    # AttributeError: 'frozenset' object has no attribute 'add'

# the tester's version: which expected tests never ran?
expected = {"TC1", "TC2", "TC3"}
ran = {"TC1", "TC3"}
print(expected - ran)                  # {'TC2'}
```

**Q&A - why use this?**
- **Q: When do I reach for a set?** A: To drop duplicates (`set(list1)` in `104_SET.py`) or to compare two groups: `expected - ran` lists the tests that never ran, `a & b` the items in both. `x in my_set` also stays fast on big collections, where `x in my_list` checks every item.
- **Q: Set or frozenset?** A: `frozenset` when the group must stay fixed, or when it has to be a dict key or an item inside another set. A normal set can't be either, because it can change: `{{1, 2}: "x"}` raises `TypeError: unhashable type: 'set'`.
- **Q: What's the gotcha?** A: `{}` is an empty dict, not a set (and the comment in `104_SET.py` calls `{}` parenthesis; they're curly braces), which is why `105_IQ.py` uses `set()`. Sets have no index and no promised order: `my_set[0]` raises `TypeError`, and sets of strings, like the ones in `105_IQ.py` and `107_IQ.py`, can print in a different order on each run. `107_IQ.py` keeps both `"TheTestingAcademy"` and `"TheTestingAcademy."`, because the trailing dot makes them different strings. And `remove()` raises `KeyError` for a missing item, while `discard()` does nothing.

#### Map and filter (ex_16)

**Concept:** `map(fn, items)` calls `fn` on every item and gives back the results; `filter(fn, items)`
keeps only the items where `fn` returns something truthy. Both hand back a lazy iterator, which is
why every file wraps them in `list()`.

**Why:** turning one list into another (milliseconds into seconds) or narrowing it down (only the
PASS results) takes one line instead of a loop with an `append`.

```mermaid
flowchart LR
    IN["response_times_ms<br/>[1200, 1500, 1800]"] -->|"map(lambda x: x/1000, ...)"| M["[1.2, 1.5, 1.8]<br/>same count, new values"]
    R["test_results<br/>PASS, FAIL, PASS, SKIP, FAIL"] -->|"filter(lambda x: x == 'PASS', ...)"| F["['PASS', 'PASS']<br/>fewer items, same values"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class IN,R src
    class M ai
    class F out
```

| File | Call | Output |
|---|---|---|
| `110_Map.py` | `list(map(sq, numbers))` | `[1, 4, 9, 16, 25]` |
| `111_IQ.py` | `list(map(upper_case, name))` | `['PRAMOD', 'DUTTA', 'QA', 'LUCKY']` |
| `112_IQ.py` | `list(map(lambda x:x/1000, response_times_ms))` | `[1.2, 1.5, 1.8]` |
| `113_Filter.py` | `list(filter(even_num, nums))` | `[2, 4, 6]` |
| `114_REAL.py` | `list(filter(lambda x: x == "PASS", test_results))` | `['PASS', 'PASS']` |
| `115_REAL_IQ.py` | `list(filter(non_empty, names))` | `['QA', 'Automation', 'Tester']` |

```python
# 110_Map.py: map calls sq on every number, so the loop goes away
numbers = [1, 2, 3, 4, 5]
def sq(x):
    return x**2
print(list(map(sq, numbers)))                            # [1, 4, 9, 16, 25]

# 112_IQ.py: a lambda instead of a named function
response_times_ms = [1200, 1500, 1800]
print(list(map(lambda x: x/1000, response_times_ms)))    # [1.2, 1.5, 1.8]

# 113_Filter.py: keep the items where the function returns True
nums = [1, 2, 3, 4, 5, 6]
def even_num(x):
    return x%2==0
print(list(filter(even_num, nums)))                      # [2, 4, 6]

# 114_REAL.py: the tester's version
test_results = ["PASS", "FAIL", "PASS", "SKIP", "FAIL"]
print(list(filter(lambda x: x == "PASS", test_results))) # ['PASS', 'PASS']

# 115_REAL_IQ.py does this with a helper; None as the function keeps truthy items, so "" goes
names = ["QA", "", "Automation", "", "Tester"]
print(list(filter(None, names)))                         # ['QA', 'Automation', 'Tester']

# the same jobs as list comprehensions
print([x/1000 for x in response_times_ms])               # [1.2, 1.5, 1.8]
print([r for r in test_results if r == "PASS"])          # ['PASS', 'PASS']
```

**Q&A - why use this?**
- **Q: `map` or `filter`?** A: `map` when every item turns into a new value (as many out as in), `filter` when you keep some items unchanged (the same number or fewer out). `112_IQ.py` maps 3 times into 3 seconds; `114_REAL.py` filters 5 results down to 2.
- **Q: What does it replace?** A: The loop-and-append pattern that `110_Map.py` keeps as a comment. A list comprehension does the same job and reads left to right, so many Python developers prefer it: `[x/1000 for x in response_times_ms]` or `[r for r in test_results if r == "PASS"]`.
- **Q: What's the gotcha?** A: Both return a one-shot iterator, not a list: `print(map(...))` shows `<map object at 0x...>`, and a second `list()` over the same object gives `[]`. In `115_REAL_IQ.py`, `return None` only works because `None` is falsy (`return False` says what it means), and `non_empty = list(...)` reuses the function's name, so the function is gone after that line.

#### Dictionaries (ex_17)

**Concept:** A dictionary stores key-value pairs in curly braces: `{"name": "Aman", "role": "SDET"}`.
You read and change a value by its key, not by position, and a value can be anything, including
a list or another dict.

**Why:** JSON API responses, config files and test-data rows are all key-value data, so a dict is
the shape most of your test data arrives in.

```mermaid
flowchart LR
    SL["student_list<br/>a list"] -->|"[0]"| S1["student_infor1<br/>a dict"]
    S1 -->|"['name']"| N["'Pramod'"]
    S1 -->|"['address']"| AD["address<br/>a dict inside the dict"]
    AD -->|"['office_address']"| O["'KA'"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class SL src
    class S1 ai
    class AD gate
    class N,O out
```

| Job | Code from the files | Result |
|---|---|---|
| Read | `my_dict["age"]` | `34` |
| Change | `my_dict["role"] = "Manual Tester"` | the old value is replaced |
| Delete | `del my_dict["age"]` | the pair is gone |
| Check a key | `"age" in my_dict` | `False` after the `del` |
| Loop | `for key, value in my_dict.items():` | `name Aman`, `role Manual Tester`, `exp 3` |
| Build from two lists | `dict(zip(keys, values))` | pairs up to the shorter list |
| Compare | `dict1 == dict2` | `True`: the order of keys doesn't matter |

```python
# 116_Dict.py: read, change, delete, loop, check a key
my_dict = {"name": "Aman", "age": 34, "role": "SDET", "exp": 3}
print(my_dict["age"])               # 34
my_dict["role"] = "Manual Tester"
del my_dict["age"]
for key, value in my_dict.items():
    print(key, value)               # name Aman / role Manual Tester / exp 3
print("age" in my_dict)             # False: in checks keys, not values

# 118_Dict_Multiple.py: a list of dicts, each with a dict inside
student_list = [
    {"name": "Pramod", "age": 67, "address": {"home_address": "ND", "office_address": "KA"}},
    {"name": "Amit", "age": 69, "address": {"home_address": "GOA", "office_address": "KA"}},
]
print(student_list[0]["name"])                       # Pramod
print(student_list[0]["address"]["office_address"])  # KA

# 120_Dcit.py: zip pairs two lists and stops at the shorter one
keys = ["name", "role", "experience", "abc"]
values = ["Aman", "SDET", 3, 67, 90]
print(dict(zip(keys, values)))      # {'name': 'Aman', 'role': 'SDET', 'experience': 3, 'abc': 67}
print({"a": 1, "b": 2} == {"b": 2, "a": 1})          # True

# safe reads: get() gives None, or your default, instead of a KeyError
print(my_dict.get("age"), my_dict.get("age", 0))     # None 0
```

**Q&A - why use this?**
- **Q: When do I reach for a dict?** A: Whenever the data has names: an API response, a config, one row of test data. `student_list[0]["address"]["office_address"]` in `118_Dict_Multiple.py` is the same path you walk through a parsed JSON response later.
- **Q: What happens with a duplicate key?** A: The last one wins, with no error. `117.py` keeps a second `"age"` line commented out; with both live, `{"age": 65, "age": 67}` is just `{'age': 67}`. Assigning to a key that exists, as `student_infor["age"] = 100` does, replaces the value the same way.
- **Q: What's the gotcha?** A: A missing key raises `KeyError`: reading `my_dict["age"]` after the `del` in `116_Dict.py` fails, while `my_dict.get("age")` gives `None`. `zip()` drops extras silently: `120_Dcit.py` passes 5 values for 4 keys and `90` disappears without a warning (Python 3.10+ raises instead with `zip(keys, values, strict=True)`). And `in` checks keys only: `"Aman" in my_dict` is `False`, `"Aman" in my_dict.values()` is `True`.

#### Classes and objects (ex_18)

**Concept:** A class is a blueprint that groups data (attributes such as `name` and `breed`) with
behaviour (methods such as `bark()` and `talk()`). An object is one thing built from it:
`chow = Dog()` builds a `Dog` object, and `chow` is the reference that points to it, as the
comment at the end of `122.py` says.

**Why:** Page Object Model pages, API clients and PyTest test classes are all classes, so every
framework from here on starts with `class`.

```mermaid
flowchart LR
    P["class Person<br/>attributes: name, id, age, email, ...<br/>methods: talk(), sleep(name), walk()"] -->|"Person()"| G["geeta"]
    P -->|"Person()"| A["amit"]
    P -->|"Person()"| N["navita"]
    D["class Dog<br/>A: name, breed, height, weight<br/>B: bark(), talk()"] -->|"Dog()"| O["a Dog object<br/>in memory"]
    CH["chow<br/>object reference"] -.->|"points to"| O

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class P,D src
    class G,A,N,O out
    class CH gate
```

The methods in `121_OOps.py` follow the same four shapes as the function types in ex_10:

| Method | Takes | Gives back | Comment in the file |
|---|---|---|---|
| `talk(self)` | nothing | nothing, it prints | |
| `sleep(self, name)` | `name` | nothing, it prints | Arg with No Return |
| `sleep2(self, name)` | `name` | `None`, written out | Arg with Return |
| `method_walk_return(self)` | nothing | `"I am walking"` | No Arg with Return |

```python
# 122.py: A = attributes, B = behaviour (methods)
class Dog:
    name = None
    breed = None
    height = None
    weight = None
    def bark(self):
        print("Barking")
        # print(name)    # NameError: name 'name' is not defined
        print(self.name)

    def talk(self):
        print("Talking")

chow = Dog()        # Dog() builds the object, chow is the reference to it

# the file stops here, so nothing prints; call a method to see it run
chow.bark()         # Barking, then None: name is still the class default
chow.name = "Chow"
chow.bark()         # Barking, then Chow
print(Dog.name)     # None: setting chow.name changed chow only

# 121_OOps.py, trimmed: one class, many objects, each its own thing
class Person:
    def method_walk_return(self):   # No Arg with Return
        return "I am walking"

geeta = Person()
amit = Person()
print(geeta is amit, geeta.method_walk_return())    # False I am walking
```

**Q&A - why use this?**
- **Q: What is `self`?** A: The object the method was called on. `chow.bark()` really runs `Dog.bark(chow)`, so inside `bark`, `self` is `chow`. That's why every method takes `self` first (the comment in `121_OOps.py` calls it Python's `this`), and why `Dog.bark()` with no object fails with `TypeError: Dog.bark() missing 1 required positional argument: 'self'`.
- **Q: Why `self.name` and not `name` inside a method?** A: Attributes in the class body are not variables the method can see. The commented-out `print(name)` in `122.py` would raise `NameError: name 'name' is not defined`; `self.name` looks the name up on the object first, then on the class.
- **Q: What's the gotcha?** A: Both files only build objects and never call a method, so they run and print nothing. And `name = None` in the class body is a class attribute, one default shared by every object: `chow.name = "Chow"` gives `chow` its own value and leaves `Dog.name` as `None`. Values that belong to each object usually get set in an `__init__` method instead.

#### Constructors (ex_18)

**Concept:** A constructor is the method Python calls for you when an object is built. In Python
it is `__init__`: `Dog("chow", "mastiff")` builds the object, then runs `__init__` with `self`
pointing at it, so each object starts with its own values.

**Why:** Without one you set every attribute by hand after building the object (`ipone.model = ...`
in `123_Create_Class.py`), and a forgotten line only shows up later as a `None`.

```mermaid
flowchart LR
    C["Dog('chow', 'mastiff')"] --> N["Python builds<br/>an empty object"]
    N --> I["the constructor runs<br/>self = the new object"]
    I --> S["self.name = nameGiven<br/>self.breed = breedGiven"]
    S --> R["chow points to<br/>the finished object"]
    M["Dog() with no arguments"] --> E["TypeError: missing 2<br/>required positional arguments"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class C,M src
    class N,I,S ai
    class R out
    class E gate
```

| File | Constructor | What running it does |
|---|---|---|
| `123_Create_Class.py` | none, and `def talk():` has no `self` | `TypeError: MobilePhone.talk() takes 0 positional arguments but 1 was given` |
| `124_Cons.PY` | `__init__(self)` | prints `I will be called, when obj is created!` |
| `125_Default_Const.py` | default: no parameters except `self` | prints nothing, the file never builds a `Dog` |
| `126_Param_Const.py` | parameterized: `nameGiven`, `breedGiven` | two dogs bark, then the last line raises `TypeError` |
| `127_IQ.py`, `130_REAL.py` | one parameter | each object prints its own name: `bobby`, `ruks` and `gugu`, `sema` |
| `128_IQ.user_input.py` | `__init__` asks for the values with `input()` | `Name is  Amit Age is  30 Phone is 999 occupation QA`, for those answers |
| `128_REAL_Example.py` | default, prints `DC`; `sum`, `sub`, `mul`, `div` do the work | `12.0 8.0 20.0 5.0`, for 10 and 2 |

```python
# 126_Param_Const.py, trimmed: the arguments go straight to __init__
class Dog:
    def __init__(self, nameGiven, breedGiven):
        print("Param C")
        self.name = nameGiven
        self.breed = breedGiven

    def bark(self):
        print("Barking! -> ", self.name)

chow = Dog("chow", "mastiff")   # Param C
chow.bark()                     # Barking! ->  chow
desi = Dog("rancho", "desi")    # Param C
desi.bark()                     # Barking! ->  rancho

# the file's last line: this class has no default constructor
# straydog = Dog()   # TypeError: Dog.__init__() missing 2 required positional arguments: 'nameGiven' and 'breedGiven'

# one class has one __init__, so default values give you both kinds of call
class Stray:
    def __init__(self, nameGiven="stray", breedGiven="desi"):
        self.name = nameGiven
        self.breed = breedGiven

print(Stray().name, Stray("chow", "mastiff").name)   # stray chow
```

**Q&A - why use this?**
- **Q: When do I reach for a constructor?** A: When an object can't work without certain values. A Page Object Model page is the usual case: `__init__(self, driver)`, because the page can do nothing without a browser.
- **Q: Can I have a default and a parameterized constructor together?** A: Not as two methods. There's no overloading as in Java: a second `__init__` replaces the first. Use default values, as `Stray` does above. If you write no `__init__` at all, Python supplies an empty one, which is why `MobilePhone()` works in `123_Create_Class.py`.
- **Q: What's the gotcha?** A: `name : None` with a colon, in `130_REAL.py` and `132.Normal_Class.py`, is not `name = None`. The colon is a type annotation and creates no attribute, so `Baby.name` raises `AttributeError`; the object only gets a `name` when `__init__` sets `self.name`. And a method without `self` fails only when called: `123_Create_Class.py` builds its object fine, then `ipone.talk()` fails because Python passes the object in as the first argument.

#### Variables in a class (ex_18)

**Concept:** `131_IV.py` puts three kinds of name side by side: `g` lives in the module (global),
`i` lives in the class (a class attribute, read through `self`), and `l` lives inside one method
(local). The fourth kind, `self.name = nameGiven` in the constructors above, lives on the object
(an instance attribute).

**Why:** Where you write a name decides who can see it and how long it lives, and a wrong guess
only shows up as an error at run time.

```mermaid
flowchart LR
    T["talk(self)"] -->|"self.i"| OBJ["the object<br/>no i here"]
    OBJ -->|"falls back to"| CLS["class Person<br/>i = 11"]
    T -->|"g, no self"| GLB["the module<br/>g = 10"]
    P["print_infor(self)"] -->|"l"| LOC["local<br/>l = 10"]
    P -->|"self.l"| ERR["AttributeError<br/>no l on object or class"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class T,P src
    class OBJ ai
    class CLS,GLB,LOC out
    class ERR gate
```

| Kind | Written as | Lives on | Read it with | Lasts until |
|---|---|---|---|---|
| Global | `g = 10` at the top of the file | the module | `g` | the program ends |
| Class attribute | `i = 11` in the class body | the class, shared by all objects | `self.i` or `Person.i` | the program ends |
| Instance attribute | `self.name = nameGiven` | one object | `self.name` | the object is gone |
| Local | `l = 10` in a method | one method call | `l`, in that method only | the method returns |

```python
# 131_IV.py: the file only defines the class, so it prints nothing; the calls at the end are added
g = 10 # Global

class Person:
    i = 11 # Instance, Class , Attribute...property
    def print_infor(self):
        l = 10 # local l varaible
        print(self.l)

    def talk(self):
        print(self.i)
        print(g)

p = Person()
p.talk()                # 11, then 10
p.i = 99                # p gets its own i
print(p.i, Person.i)    # 99 11
p.print_infor()         # AttributeError: 'Person' object has no attribute 'l'
```

**Q&A - why use this?**
- **Q: When do I use a class attribute and when an instance attribute?** A: A class attribute for one value every object shares, such as a base URL. An instance attribute, set in `__init__`, for anything that differs per object, such as the name in `127_IQ.py`.
- **Q: Is `i = 11` an instance variable?** A: No, although the comments in `131_IV.py` and `125_Default_Const.py` use that name for attributes in the class body. It lives on the class, and `self.i` finds it because Python checks the object first, then the class. An object gets its own copy only when you assign through it: `p.i = 99` leaves `Person.i` at 11.
- **Q: What's the gotcha?** A: `l` and `self.l` are different names. `print_infor` sets the local `l` and then reads `self.l`, so calling it raises `AttributeError`, while `print(l)` would print 10. The file never calls that method, so it runs clean: a method's errors only appear when the method runs.

#### Encapsulation (ex_18)

**Concept:** Encapsulation keeps an object's data behind its own methods, so outside code asks
`show_me_account_number()` instead of reading `__account_number` directly. Python marks the access
level in the name: no underscore is public, `_name` is protected by convention, `__name` is private.

**Why:** Anything public can be read from anywhere, which is how a password ends up on screen:
`134_WEcap_Secure.py` loads its credentials safely, then `print(vwo_object_ref.password)` still works.

```mermaid
flowchart TD
    OUT["Code outside the class<br/>obj = TestExample()"] -->|"obj.driver"| PUB["self.driver<br/>public"]
    OUT -->|"obj._config"| PRO["self._config<br/>protected: it works,<br/>but the _ says don't"]
    OUT -.->|"obj.__api__key<br/>AttributeError"| PRI["self.__api__key<br/>private: stored as<br/>_TestExample__api__key"]
    OUT -->|"obj.show()"| SHOW["show()<br/>runs inside the class"]
    SHOW --> PRI

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef pack fill:#8250df,stroke:#4a1f8f,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class OUT src
    class PUB out
    class PRO gate
    class PRI pack
    class SHOW ai
```

| Level | From `138_PPP.py` | From outside the class | What really happens |
|---|---|---|---|
| Public | `self.driver` | `obj.driver` works | a plain attribute |
| Protected | `self._config` | `obj._config` works, but you shouldn't | nothing is enforced, the `_` is a convention |
| Private | `self.__api__key` | `obj.__api__key` raises `AttributeError` | Python renames it to `_TestExample__api__key` |

The folder builds up one step at a time:

| File | What it adds | What's still open |
|---|---|---|
| `132.Normal_Class.py` | a `Car` with everything public | anyone can read or change `lambo.name` |
| `133_WEcap.py` | a login check with the email and password written in the code | the password sits in the source and in git history |
| `134_WEcap_Secure.py` | the same check, with the expected values read from `.env` by `load_dotenv()` | `self.password` is public, and the file prints it |
| `135_Ecap_Better.py` | `public_pramod`, `_protected_baby`, `__private_baby`; `wife()` and `mother()` read the private one from inside | line 19 reads it from outside, so the script stops there with `AttributeError` |
| `136_Ecap.py` | a `Bank` whose `__account_number` comes out only through a method | the caller passes `is_auth` itself, so `True` always gets in |
| `137_REAL.py` | a `Home` with the same three levels | `mom` and `__wife` are indented inside `__init__`, so they are local functions, not methods |
| `138_PPP.py` | private methods behind one public `work()` | `__api__key` is still a hardcoded value |

To run `134_WEcap_Secure.py`, copy the template first. `.env` is git-ignored, `.env-sample` is the
committed template, and `load_dotenv()` looks for `.env` from the script's folder upward:

```bash
# from the repo root, on a fresh clone
cp .env-sample .env
pip install python-dotenv
printf 'sample\nsample_password\n' | python3 chapter_15_Python_PyTest/ex_18_OOPs_Python/04_Encapsulation/134_WEcap_Secure.py
# Enter the vwo login email Enter the vwo login password Allowed, Login Sucess
# sample_password
# posix
```

```python
# 138_PPP.py, trimmed: the three levels
class TestExample:
    def __init__(self):
        self.driver = "Chrome"          # public
        self._config = "STAG"           # protected, by convention only
        self.__api__key = "ABC12345"    # private
    def show(self):
        print(f"API Key: {self.__api__key}")    # inside the class, the short name works

obj = TestExample()
print(obj.driver, obj._config)      # Chrome STAG
obj.show()                          # API Key: ABC12345
# print(obj.__api__key)             # AttributeError: 'TestExample' object has no attribute '__api__key'
print(obj._TestExample__api__key)   # ABC12345: renamed, not locked

# 136_Ecap.py, trimmed: the private value comes out only through a method
class Bank:
    def __init__(self, account_number, balance):
        self.balance = balance                  # public
        self.__account_number = account_number  # private
    def show_me_account_number(self, is_auth):
        if is_auth == True:
            print(self.__account_number)
        else:
            print("Not Allowed!")

icici = Bank(9876543210, 100)
icici.show_me_account_number(False)     # Not Allowed!
icici.show_me_account_number(True)      # 9876543210
```

**Q&A - why use this?**
- **Q: When do I reach for `__private`?** A: For values outside code shouldn't touch (an account number, an API key) and for helper steps that only make sense inside the class, such as `__private_method1` and `__private_method2` behind the public `work()` in `138_PPP.py`.
- **Q: Is `__private` really private?** A: No. Python renames it, which is called name mangling, so `obj._TestExample__api__key` still returns `ABC12345`. It prevents accidents, not determined access, so a real secret belongs in `.env` or a secret store, not in a class attribute.
- **Q: What's the gotcha?** A: `load_dotenv()` does not overwrite variables that already exist, and Windows already sets `USERNAME`. So on Windows `134_WEcap_Secure.py` compares against your Windows login name and prints `Login Failed` even with the right input. Use `load_dotenv(override=True)`, or pick a key name the system doesn't use, such as `VWO_USERNAME`.

#### Inheritance (ex_18)

**Concept:** Inheritance lets a class reuse another class's attributes and methods:
`class LoginTest(BaseTest)` gets `setUp()` from `BaseTest` without writing it again. The class
in brackets is the parent (base) class, the new one is the child.

**Why:** Every test needs the same setup (open a browser, log in, connect to a DB), and writing it
once in a base class means one place to fix it.

```mermaid
flowchart TB
    subgraph SI["Single: 139"]
        B1["BaseTest"] --> L1["LoginTest"]
    end
    subgraph MI["Multiple: 140, 141"]
        A2["APIBase"] --> T2["TestHybrid"]
        D2["DBBase"] --> T2
    end
    subgraph ML["Multilevel: 142"]
        S3["TestSuite"] --> B3["BaseTest"] --> U3["UITest"]
    end
    subgraph HI["Hierarchical: 143, 145"]
        B4["BaseTest"] --> L4["LoginTest"]
        B4 --> G4["SignupTest"]
    end
    subgraph HY["Hybrid: 144"]
        B5["Base"] --> A5["A"]
        B5 --> X5["B"]
        A5 --> C5["C"]
        X5 --> C5
    end
    SI ~~~ MI ~~~ ML ~~~ HI ~~~ HY

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class B1,A2,D2,S3,B4,B5 src
    class B3,A5,X5 ai
    class L1,T2,U3,L4,G4,C5 out
```

| Type | File | Shape | In a test framework |
|---|---|---|---|
| Single | `139_SI.py` | one parent, one child | `LoginTest(BaseTest)` |
| Multiple | `140_MI.py`, `141_MI_002.py` | two parents, one child | a test that needs both `APIBase` and `DBBase` |
| Multilevel | `142_ML.py` | grandparent, parent, child | `TestSuite` -> `BaseTest` -> `UITest` |
| Hierarchical | `143_HI.py`, `145_REAL.py` | one parent, many children | `LoginTest` and `SignupTest` share `BaseTest` |
| Hybrid | `144_Hybrid.py` | a mix: `C(A, B)`, both from `Base` | the diamond shape |

```python
# 145_REAL.py: the child classes reuse the parent's __init__ and setup()
class BaseTest:
    def __init__(self, browser):
        self.browser = browser
    def setup(self):
        print(f"Launching {self.browser}")

class LoginTest(BaseTest):
    def run_test(self):
        self.setup()
        print("Running login test...")

LoginTest("chrome").run_test()      # Launching chrome / Running login test...

# 141_MI_002.py: both parents have money(); the first parent listed wins
class Father1:
    def money(self):
        print("F1 Money")
class Father2:
    def money(self):
        print("F2 Money")
class Child(Father2, Father1):
    def give_money(self):
        print("Son")
        self.money()

Child().give_money()                                # Son / F2 Money
print([c.__name__ for c in Child.__mro__])          # ['Child', 'Father2', 'Father1', 'object']
```

**Q&A - why use this?**
- **Q: When do I reach for inheritance?** A: When several classes share the same steps. `145_REAL.py` writes the browser launch once in `BaseTest`, and `LoginTest` and `SignupTest` only add their own `run_test()`. PyTest base classes and Page Object Model base pages work the same way.
- **Q: With two parents, whose method runs?** A: Python follows the method resolution order (MRO): the child first, then the parents left to right, then `object`. `Child(Father2, Father1)` prints `F2 Money`; swap the order and it prints `F1 Money`. In `144_Hybrid.py` the order is `C, A, B, Base, object`, so `Base` is checked once, after both `A` and `B`.
- **Q: What's the gotcha?** A: Private names don't carry over by their short name. `139_SI.py` gives `BaseTest` a `__driver2`; `LoginTest().driver` returns `chrome`, but `LoginTest().__driver2` raises `AttributeError`, because Python stored it as `_BaseTest__driver2`. Use a single underscore for anything child classes should use.

#### Polymorphism: overloading and overriding (ex_18)

**Concept:** Polymorphism means one method name doing different work. Overriding: a child class
writes its own `run()`, replacing the parent's. Overloading: one method accepting different
numbers of arguments, which Python does with default values, not with several `def`s.

**Why:** A runner can call `t.run()` on any test object and get the right behaviour, without
`if` checks on what kind of test it is.

```mermaid
flowchart LR
    CALL["t.run()"] --> Q{"Which class<br/>is t?"}
    Q -->|"BaseTest()"| BR["BaseTest.run<br/>Base test execution"]
    Q -->|"LoginTest()"| LGR["LoginTest.run<br/>Login test execution"]
    Q -->|"APITest()"| AR["APITest.run<br/>API test execution"]

    O1["def add(self, a, b)"] -.->|"replaced by"| O2["def add(self, a, b, c=10)<br/>the last def wins"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class CALL,O1 src
    class Q gate
    class BR,LGR,AR out
    class O2 ai
```

| | Overloading | Overriding |
|---|---|---|
| Where | two methods with one name in the same class | the same method in a parent and a child |
| Python's answer | the last `def` replaces the earlier one; use default values | the child's version runs for child objects |
| Files | `146`-`149` | `150_MOderride.py`, `151_MOverride.py` |
| Example | `make_http_request(url, auth=None)` in `149_IQ.py` | `LoginTest.run()` over `BaseTest.run()` |

```python
# 148_REAL_Mloading.py: the second add replaces the first, c=10 covers both calls
class MathClass:
    def add(self, a, b):
        return a + b

    def add(self, a, b, c=10):
        return a + b + c

obj_ref = MathClass()
print(obj_ref.add(3, 4, 5))         # 12
print(obj_ref.add(3.14, 4.14))      # 17.28: c is 10, not missing

# 151_MOverride.py, trimmed: the same call, a different run() per class
class BaseTest:
    def run(self):
        print("Base test execution")

class LoginTest(BaseTest):
    def run(self):  # overriding
        print("Login test execution")

class APITest(BaseTest):
    def run(self):  # overriding
        print("API test execution")

for t in [BaseTest(), LoginTest(), APITest()]:
    t.run()     # Base test execution / Login test execution / API test execution
```

**Q&A - why use this?**
- **Q: When do I override?** A: When a child needs the same step done differently. Every test class has a `run()`, so the runner just calls `t.run()`. The files switch between classes by commenting lines in and out (`# t = LoginTest()` in `150_MOderride.py`); the loop above runs all three.
- **Q: Does Python support overloading?** A: Not as Java does. A second `def add` replaces the first, which is why `146_MLoading.py` keeps its second version commented out. Defaults give the same effect: `say_name(self, name, lastname="Dutta")` in `147_MLoading_Default_Params.py` takes one or two names, and `make_http_request(url, auth=None)` in `149_IQ.py` works with or without auth.
- **Q: What's the gotcha?** A: The earlier `def` is gone, not hidden. In `147_MLoading_Default_Params.py`, `say_name("Dutta")` prints `Hi, Dutta Dutta`, because the second version ran with its default last name. And an override replaces the parent's code entirely: to keep it, call `super().run()` inside the child's `run()` first.

#### Abstraction (ex_18)

**Concept:** Abstraction shows what a class must do and hides how. An abstract class inherits
from `ABC` and marks methods with `@abstractmethod`: it can't be built itself, and every child
must write those methods before it can be built.

**Why:** A framework can say "every browser has a `start()`" once, and Python refuses to build a
browser class that forgot it, instead of failing halfway through a test run.

```mermaid
flowchart TB
    BM["BrowserManger(ABC)<br/>start(): abstract<br/>stop(): shared code"] -->|"inherits"| CB["ChromeBrowser<br/>writes start()"]
    BM -->|"inherits"| NB["a class without start()"]
    CB --> OK["ChromeBrowser() builds<br/>start(), then the shared stop()"]
    NB --> ERR["TypeError when you build it:<br/>Can't instantiate abstract class"]
    BM -.->|"BrowserManger()"| ERR

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class BM src
    class CB,NB ai
    class OK out
    class ERR gate
```

| File | Abstract class | What the child must write |
|---|---|---|
| `152_Abs.py` | `Animal(ABC)` with an `__init__` | `sound()`; `Dog` prints `Bark!` |
| `153_Abs_Part1.py` | `Father(ABC)` | `loan()`; `Amit` prints `Giving the 50K loan` |
| `154_REAL_Example.py` | `BrowserManger(ABC)`, with a shared `stop()` | `start()` only; `stop()` is inherited |
| `155_Hide_Abs.py` | `GearBox(ABC)` and `Engine` | `setGear()`, `start()`, `stop()`; `drive()` calls all three |
| `156_Ex.py` | `ExcelReader(ABC)` -> `Browser` | `readFromExcel()`, `startBrowser()`, `stopBrowser()` |

```python
# 154_REAL_Example.py: start() is a rule, stop() is shared code
from abc import ABC, abstractmethod

class BrowserManger(ABC):
    @abstractmethod
    def start(self):
        pass

    def stop(self):
        print("Stop command, common")

class ChromeBrowser(BrowserManger):
    def start(self):
        # t = ChromeDriver()
        print("We are starting the chrome")

tc = ChromeBrowser()
tc.start()      # We are starting the chrome
tc.stop()       # Stop command, common

# what the rule prevents
# BrowserManger()   # TypeError: Can't instantiate abstract class BrowserManger without an implementation for abstract method 'start'
class FirefoxBrowser(BrowserManger):
    pass
# FirefoxBrowser()  # TypeError: the same error: start() was never written
```

**Q&A - why use this?**
- **Q: When do I reach for an abstract class?** A: When several classes must offer the same steps but do them differently: Chrome and Firefox both `start()`, every test case in `156_Ex.py` must read Excel and start and stop a browser. The abstract class is the checklist, and shared code like `stop()` lives there too.
- **Q: How is this different from inheritance?** A: Plain inheritance hands down working code; an abstract method hands down an obligation. `BrowserManger` gives `stop()` away but only names `start()`, so each child decides how to start.
- **Q: What's the gotcha?** A: `@abstractmethod` only works in a class that inherits `ABC`. In `155_Hide_Abs.py`, `Engine` doesn't, so its abstract methods aren't checked: a `Car` without `start()` and `stop()` still builds, and calling `start()` quietly returns `None`. The check runs when you build the object, not when you define the class.

#### Static members (ex_18)

**Concept:** A static member belongs to the class, not to any one object. In Python that's a class
attribute (`mentor = "PrrammodDutta"` in `157_Static.py`), shared by every object, or a
`@staticmethod`, a method with no `self` that you call on the class itself.

**Why:** Helpers like reading Excel or opening a DB connection need no per-object data, so
`ExcelReader.readExcelFile()` can be called from any test without building an object first.

```mermaid
flowchart LR
    CLS["class AITB<br/>mentor: one copy<br/>display2(): static, no self"] --> S1["s1 = AITB('Amit')<br/>name: Amit"]
    CLS --> S2["s2 = AITB('Lucky')<br/>name: Lucky"]
    S1 -.->|"reads"| CLS
    S2 -.->|"reads"| CLS
    TC1["TC1.runTC()"] -->|"no object needed"| EX["ExcelReader.readExcelFile()"]
    TC1 --> DB["MYSQLDBConnection.readMySQLFile()"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class CLS src
    class S1,S2,TC1 ai
    class EX,DB out
```

| | Instance method | `@staticmethod` |
|---|---|---|
| First parameter | `self`, the object | none |
| Can read `self.name` | yes | no |
| Call it as | `s1.display()` | `AITB.display2()` (or `s1.display2()`) |
| Good for | behaviour that depends on the object | utilities: reading files, DB calls, formatting |

```python
# 157_Static.py, trimmed: one mentor for every object, a method with no self
class AITB:
    mentor = "PrrammodDutta"

    def __init__(self, name):
        self.name = name

    def display(self):
        print("Hi,", self.name, "Your Mentor is " + AITB.mentor)

    @staticmethod
    def display2():
        print("Static Method!")

s1 = AITB("Amit")
s2 = AITB("Lucky")
s1.display()        # Hi, Amit Your Mentor is PrrammodDutta
s2.display()        # Hi, Lucky Your Mentor is PrrammodDutta
AITB.display2()     # Static Method!

# 158_REAL.py: test cases call shared utilities on the class
class ExcelReader:
    @staticmethod
    def readExcelFile():
        print("Reading from Excel")

ExcelReader.readExcelFile()     # Reading from Excel
```

**Q&A - why use this?**
- **Q: When do I use `@staticmethod`?** A: For a helper that needs nothing from the object. `ExcelReader.readExcelFile()` and `MYSQLDBConnection.readMySQLFile()` in `158_REAL.py` are called by `TC1` and `TC2` alike, and nobody builds an `ExcelReader`.
- **Q: What does a class attribute replace?** A: Copying the same value into every object. `AITB.mentor = "New"` changes it for `s1` and `s2` at once, because both read the one copy on the class.
- **Q: What's the gotcha?** A: Assigning through an object doesn't change the shared value: `s1.mentor = "Own"` gives `s1` its own attribute, and `s2.mentor` and `AITB.mentor` stay as they were. That's why `display()` reads `AITB.mentor` rather than `self.mentor`. And in `158_REAL.py`, `tc2 = TC1()` builds a second `TC1`, so `TC2` is defined but never runs.

#### Exceptions (ex_18)

![Python Exceptions: try, except, no error, finally always runs, raise your own exception](docs/book/images/lab-15-python-exceptions.webp)

**Concept:** an exception is the error Python raises when a line can't run (`10/0`, `int("a")`,
`1 + "1"`). `try`/`except` catches it so the program carries on, `finally` runs whether or not
something failed, and `raise` throws an error of your own.

**Why:** one bad input, a dead URL or a missing file shouldn't crash the whole test run; you
catch the failure, report it and clean up.

| Script | Line | Error it shows |
|---|---|---|
| `159_Exceptions.py` | `print(a)` | `NameError: name 'a' is not defined` |
| `160_E1.py` | `print(10/0)` | `ZeroDivisionError` |
| `161_Ex.py` | `print(1 + "1")` | `TypeError: unsupported operand type(s) for +: 'int' and 'str'` |
| `162.py` | `print(int("a"))` | `ValueError: invalid literal for int() with base 10: 'a'` |
| `163.py` | `my_list[4]` | `IndexError: list index out of range` |
| `164.py` | `while True print(...)` | `SyntaxError: invalid syntax` |

```mermaid
flowchart LR
    T["try:<br/>risky lines"] -->|no error| F["finally:<br/>always runs"]
    T -->|error raised| M{"matching<br/>except?"}
    M -->|"except ValueError"| H["handle it,<br/>carry on"]
    M -->|none matches| C["program crashes<br/>with a traceback"]
    H --> F
    R["raise InvalidAgeException"] -.-> M

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class T,R src
    class M gate
    class H,F out
    class C ai
```

```python
# 169_Finally.py: one except per error type, finally always runs
try:
    a = int(input("Enter num 1"))
    b = int(input("Enter num 2"))
    c = a / b
    print(c)
except ValueError:
    print("Value Error")              # typed abc
except ZeroDivisionError:
    print("Div Error")                # typed 0 for num 2
finally:
    print("I will always execute!")   # printed in every case

# 172_Exceptions.py: your own exception class
class InvalidAgeException(Exception):
    pass

def can_you_drink(age):
    if age < 18:
        raise InvalidAgeException("You can't drink!")
    else:
        print("You can drink!")

can_you_drink(25)      # You can drink!
# can_you_drink(17)    # InvalidAgeException: You can't drink!
```

```bash
cd chapter_15_Python_PyTest/ex_18_OOPs_Python
printf '10\n0\n' | python3 09_Exceptions/169_Finally.py    # Div Error, then I will always execute!
python3 09_Exceptions/173_FIO.py                            # prints test.json
```

**Q&A - why use this?**
- **Q: When do I reach for `try`/`except`?** A: Around anything you don't control: user input, network calls (`170_REAL.py` catches `requests.exceptions.ConnectionError` and `Timeout`) and files (`173_FIO.py` catches `FileNotFoundError`).
- **Q: What does it replace?** A: Checking every value with an `if` before using it. One `try` covers all the risky lines, and `except (ZeroDivisionError, ValueError, TypeError, NameError):` in `167_Fix2py` handles several error types with one block.
- **Q: What's the gotcha?** A: Python uses the first `except` that matches, so the catch-all `except Exception as e` goes last, as in `170_REAL.py`. A `SyntaxError` (`164.py`) can't be caught at all, because the file never starts. And `173_FIO.py` opens `09_Exceptions/test.json` relative to where you run it, so run it from `ex_18_OOPs_Python/` or you get the `FileNotFoundError` it's there to catch.

#### The os module (ex_18)

![Python os Module: folders, files, paths, environment and system around import os](docs/book/images/lab-15-python-os-module.webp)

**Concept:** `os` is Python's built-in bridge to the operating system: the current folder,
creating and deleting folders and files, building paths, reading environment variables and
asking about the machine. The full list of common functions, grouped with a table and an
example per group, is in
[`learnings/python-os-module-cheatsheet.md`](learnings/python-os-module-cheatsheet.md).

**Why:** test frameworks constantly touch the file system (test data, screenshots, reports)
and read config like `BASE_URL` or API keys from the environment, and `os` does both in a way
that works on Windows, macOS and Linux.

| Script | What it does |
|---|---|
| `174_OS.py` | `os.name`, `os.getcwd()`, `os.listdir()`, then `os.remove()` and `os.rename()` on a file |
| `175.py` | makes `demo_output/`, writes `hello.txt`, checks it exists and its size, then removes both |
| `176_Env.py` | reads `TOKEN` with `os.getenv()` (prints `None` when it isn't set) |

```mermaid
flowchart LR
    OS["import os"] --> D["Folders<br/>getcwd, listdir,<br/>makedirs, walk"]
    OS --> F["Files<br/>remove, rename,<br/>stat"]
    OS --> P["os.path<br/>join, exists,<br/>abspath, splitext"]
    OS --> E["Environment<br/>getenv, environ"]
    OS --> S["System<br/>name, sep,<br/>cpu_count, getpid"]
    P --> T["testdata/login.json<br/>found from any folder"]
    E --> C["BASE_URL, API keys<br/>kept out of code"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class OS src
    class D,F,P,E,S ai
    class T,C out
```

```python
# 175.py: make a folder, write a file, check it, clean up
import os

print("CWD:", os.getcwd())
print("OS:", os.name)                          # posix on macOS and Linux, nt on Windows

folder = os.path.join(os.getcwd(), "demo_output")
os.makedirs(folder, exist_ok=True)             # no error if it already exists

file_path = os.path.join(folder, "hello.txt")
with open(file_path, "w") as f:
    f.write("Hello from the os module")

print("Exists?", os.path.exists(file_path))    # Exists? True
print("Size:", os.path.getsize(file_path), "bytes")
print("Files:", os.listdir(folder))            # Files: ['hello.txt']

os.remove(file_path)
os.rmdir(folder)                               # only works on an empty folder
print("Cleaned up:", not os.path.exists(folder))
```

```bash
TOKEN=abc123 python3 10_OS_Module/176_Env.py    # abc123
```

**Q&A - why use this?**
- **Q: When do I reach for `os`?** A: Any time a test reads a data file, saves a screenshot or report, or needs config like `BASE_URL` or a `TOKEN` from the environment instead of hard-coding it.
- **Q: What does `os.path.join()` replace?** A: Gluing paths with `"folder" + "/" + "file"`, which breaks on Windows. `join` picks the right separator for the OS.
- **Q: What's the gotcha?** A: `os.getcwd()` is where you *ran* Python from, not where the script lives, so `open("testdata/x.json")` fails when you run from another folder. Use `os.path.dirname(os.path.abspath(__file__))`. And `os.remove()` or `os.rename()` on a file that isn't there raises `FileNotFoundError`, so check with `os.path.exists()` first.

#### Modules and packages (ex_18)

![Modules and Packages: a package folder with __init__.py and two modules, imported by 177_Util.py](docs/book/images/lab-15-python-packages.webp)

**Concept:** a module is one `.py` file of functions; a package is a folder of modules with an
`__init__.py`, so you can import from it by folder name: `from package import util_module`.

**Why:** shared helpers (file readers, API clients, waits) live in one place and every test
imports them, instead of the same function being copied into ten scripts.

```mermaid
flowchart LR
    subgraph PKG["package/"]
        I["__init__.py"]
        M1["util_module.py<br/>def blah()"]
        M2["util_module2.py<br/>def blahblah()"]
    end
    U["177_Util.py"] -->|"from package import<br/>util_module, util_module2"| PKG
    U --> O["das<br/>das"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class I,M1,M2 ai
    class U src
    class O out
```

```python
# package/util_module.py
def blah(name):
    print(name)

# package/util_module2.py
def blahblah(name):
    print(name)

# 177_Util.py: import two modules from the package and call them
from package import util_module, util_module2

util_module2.blahblah("das")   # das
util_module.blah("das")        # das
```

```bash
cd chapter_15_Python_PyTest/ex_18_OOPs_Python/11_Package
python3 177_Util.py
```

| | `package/` | `normal_dir/` |
|---|---|---|
| Has `__init__.py` | yes | no |
| What it is | a regular package | a plain folder (Python 3 can still import it as a "namespace package") |
| Use it for | shared helpers your tests import | anything you don't import |

**Q&A - why use this?**
- **Q: When do I make a package?** A: The moment two test files need the same helper. Move it into a module inside a package and import it from both.
- **Q: What does it replace?** A: Copy-pasting the same function into every script, where fixing a bug means fixing it everywhere.
- **Q: What's the gotcha?** A: Python looks for `package/` in the folder of the script you run (plus `sys.path`), not in your current folder. `177_Util.py` works from anywhere because `package/` sits next to it, but the same import in a script under `12_PyTest/` fails with `ModuleNotFoundError: No module named 'package'`.

#### PyTest basics (ex_18)

![PyTest Basics: test_*.py files are collected, asserts run, the report shows PASSED and FAILED, run with pytest -v](docs/book/images/lab-15-python-pytest.webp)

**Concept:** PyTest finds files named `test_*.py`, runs every `test_` function in them, and
reports each one as PASSED or FAILED based on its `assert`. The longer reference is in
[`12_PyTest/PyTest.cheatSheet.md`](chapter_15_Python_PyTest/ex_18_OOPs_Python/12_PyTest/PyTest.cheatSheet.md).

**Why:** it replaces print-and-eyeball scripts with one command that runs every check and
tells you exactly which one failed and what the values were.

```mermaid
flowchart LR
    F["test_178.py<br/>test_179.py"] --> C["collect<br/>every test_ function"]
    C --> R["run each assert"]
    R -->|true| P["PASSED"]
    R -->|false| X["FAILED<br/>shows both sides"]
    P --> S["2 failed, 2 passed"]
    X --> S

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class F src
    class C,R ai
    class P,S out
    class X gate
```

```python
# test_179.py: two tests pass, one fails on purpose
def test_positive():
    assert 4 != 5

def test_positive2():
    assert 4 != 5

def test_negative():
    assert 4 == 5

# test_178.py: a marked test you can select with -m reg
import pytest

@pytest.mark.reg
def test_check():
    assert 3 == 4
```

```bash
cd chapter_15_Python_PyTest/ex_18_OOPs_Python/12_PyTest
uv run pytest -v
# FAILED test_178.py::test_check - assert 3 == 4
# FAILED test_179.py::test_negative - assert 4 == 5
# 2 failed, 2 passed, 1 warning
```

| Command | What it does |
|---|---|
| `pytest -v` | one line per test with its name and result |
| `pytest test_179.py` | run one file |
| `pytest -k negative` | run tests whose name contains `negative` |
| `pytest -m reg` | run only tests marked `@pytest.mark.reg` |
| `pytest -x` | stop at the first failure |

**Q&A - why use this?**
- **Q: When do I reach for PyTest?** A: From now on, every check you'd have written as a `print` becomes a `test_` function with an `assert`, and `pytest` runs them all.
- **Q: What does it replace?** A: `if result != expected: print("fail")`. A plain `assert` is enough: PyTest rewrites it to show both sides when it fails (`assert 4 == 5`).
- **Q: What's the gotcha?** A: Names matter: a file not called `test_*.py` (or `*_test.py`), or a function without the `test_` prefix, is skipped silently. And `@pytest.mark.reg` prints `PytestUnknownMarkWarning` until you register the marker, for example in `pyproject.toml` under `[tool.pytest.ini_options]` with `markers = ["reg: regression tests"]`.

#### pip vs uv (ex_18)

![pip vs uv in Python: package installation, virtual environments and workflow differences](docs/book/images/lab-15-pip-vs-uv.webp)

**Concept:** pip installs packages from PyPI. uv (written in Rust) installs packages too, and also
creates the virtual environment, pins the Python version and writes a lock file, all from one
tool.

**Why:** everyone in the batch gets the same Python and the same package versions from one
command, instead of "works on my machine".

This repo is now a uv project: [`.python-version`](.python-version) pins Python 3.13,
[`pyproject.toml`](pyproject.toml) lists `openai`, `playwright`, `pytest` and `selenium`, and
[`uv.lock`](uv.lock) records the exact versions. `src/aitesterblueprin4x/` is the stub package
`uv init` creates.

```mermaid
flowchart LR
    subgraph PIP["pip style"]
        P1["python3 -m venv .venv"] --> P2["source .venv/bin/activate"]
        P2 --> P3["pip install -r requirements.txt"]
    end
    subgraph UV["uv style"]
        U1["uv sync<br/>reads pyproject.toml + uv.lock"] --> U2["uv run pytest"]
    end

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class P1,P2,P3 src
    class U1,U2 out
```

```bash
# pip style: three separate steps
python3 -m venv .venv
source .venv/bin/activate
python -m pip install pytest

# uv style, in this repo
uv sync                 # creates .venv with Python 3.13 and every locked package
uv add requests         # adds a dependency to pyproject.toml and uv.lock
uv run pytest -v        # runs inside .venv, no activate needed
```

| | pip | uv |
|---|---|---|
| Installs packages | yes | yes, much faster |
| Creates the venv | no, `python -m venv` does | yes, `uv venv` or `uv sync` |
| Dependency file | `requirements.txt` | `pyproject.toml` + `uv.lock` |
| Pins the Python version | no | yes, `.python-version` |

**Q&A - why use this?**
- **Q: When do I use uv instead of pip?** A: For new projects and shared repos like this one. Use pip when a project only ships a `requirements.txt`, or when you're on a machine without uv.
- **Q: What does uv replace?** A: The `venv` + `pip install` + `requirements.txt` + `pip freeze` routine, and a separate tool for switching Python versions.
- **Q: What's the gotcha?** A: Commit `pyproject.toml`, `uv.lock` and `.python-version`, never `.venv/`. And the `python3` on your PATH isn't the project's Python: on a machine where `python3 -m pytest` says `No module named pytest`, `uv run pytest` still works, because it uses `.venv`.

</details>

### Chapter 16: AI Agents with CrewAI

![Three agents handle triage, root cause and test strategy.](docs/book/images/chapter-16.webp)

A crew separates responsibilities by giving each agent a role and each task a deliverable. Start with the login test analyst. Its pytest wrapper calls the crew and prints the answer. A green run shows the call completed. To establish that the test cases are good, you still need assertions or an evaluation rubric. [Analyst test](chapter_16_AI_Agent_Crew_AI/test_02_analyst_Agent_pytest.py) · [CrewAI task concepts](https://docs.crewai.com/en/concepts/tasks)

**Read a handoff.** In the research-and-write example, the research task produces material for the writer. In bug triage, the downstream reader needs evidence for severity, a suspected cause and a test strategy. Open the saved demo to see the outputs without calling live Jira or a model. Then compare a root-cause hypothesis with what the ticket actually establishes. [Research and writer crew](chapter_16_AI_Agent_Crew_AI/test_03_Research_Write_AIAgent.py) · [Saved triage demo](chapter_16_AI_Agent_Crew_AI/crewai-bug-triage-demo/index.html)

<details>
<summary>Agent roles, crew handoffs and the Jira triage UI</summary>

![CrewAI Architecture in Python: a crew runs tasks in order, agents use an LLM and optional tools](docs/book/images/lab-16-crew-arch.webp)

**Concept:** CrewAI is a Python framework where you describe an AI agent like a team member
(role, goal, backstory, an LLM as its brain), hand it a `Task` (description + expected output),
and let a `Crew` run the tasks and return a `CrewOutput`.

**Why:** a plain LLM call is one prompt, one answer. CrewAI gives the prompt structure (who the
agent is, what done looks like) and lets several agents pass work along: draft, then review.

#### Agent, Task, Crew

| Building block | What you set | In this chapter |
|---|---|---|
| `LLM` | model, api_key, base_url | Groq, through its OpenAI-compatible URL |
| `Agent` | role, goal, backstory, llm, tools | a senior QA engineer with 15 years of experience |
| `Task` | description, expected_output, agent, context | 5-10 P0 test cases for the app.vwo.com login page |
| `Crew` | agents, tasks, process | one agent, one task, sequential |

```mermaid
flowchart LR
    IN["Input<br/>feature text"] --> CREW
    subgraph CREW["Crew: Process.sequential"]
        AG["Agent<br/>role, goal, backstory"] --> TK["Task<br/>description, expected_output"]
        LLM["LLM: Groq<br/>the brain"] -.-> AG
    end
    CREW --> OUT["CrewOutput<br/>result.raw"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class IN src
    class AG,LLM ai
    class TK gate
    class OUT out
```

#### The analyst agent, as a script and as a pytest test

![CrewAI Analyst Agent: a login feature goes to a QA Engineer agent with a Groq LLM brain, the Task returns 5-10 test cases, run with python test_01 or pytest test_02, 1 passed](docs/book/images/lab-16-crewai-analyst-agent.webp)

[`test_01_analyst_Agent.py`](chapter_16_AI_Agent_Crew_AI/test_01_analyst_Agent.py) runs the crew
with `python`. [`test_02_analyst_Agent_pytest.py`](chapter_16_AI_Agent_Crew_AI/test_02_analyst_Agent_pytest.py)
builds the same crew and runs `kickoff()` inside a `test_` function, so pytest collects it.

```python
# test_02_analyst_Agent_pytest.py, trimmed
load_dotenv()  # GROQ_API_KEY, GROQ_MODEL, GROQ_BASE_URL from chapter_16_AI_Agent_Crew_AI/.env
groq_llm = LLM(
    model=f"openai/{os.getenv('GROQ_MODEL')}",   # GROQ_MODEL=openai/gpt-oss-120b
    api_key=os.getenv("GROQ_API_KEY"),
    base_url=os.getenv("GROQ_BASE_URL"),
)
qa_agent = Agent(
    role="QA Engineer",
    goal="Analyse the feature or the requirements, and create 5-10 test cases out of it.",
    backstory="You are a senior QA engineer with 15 years of experience in test planning",
    llm=groq_llm,
)
test_case_create = Task(
    description="Create 5-10 Testcase",
    expected_output="A numbered list of 5-10 test cases for a app.vwo.com Login page "
                    "with username, password, submit button and remember me",
    agent=qa_agent,
)
crew = Crew(agents=[qa_agent], tasks=[test_case_create], verbose=True)

@pytest.mark.agent
def test_crewrunAgent():
    print(crew.kickoff())
```

```bash
# from the repo root
uv add crewai                                             # needs openai<3, see the gotcha below
uv run python chapter_16_AI_Agent_Crew_AI/test_01_analyst_Agent.py
uv run pytest chapter_16_AI_Agent_Crew_AI/test_02_analyst_Agent_pytest.py -s
# 1 passed
```

**Q&A - why use this?**
- **Q: When do I reach for CrewAI?** A: When the job has roles and hand-offs (analyst drafts test cases, reviewer checks coverage) and you want each step's prompt and expected output written down, not buried in one long prompt.
- **Q: What does it replace?** A: The hand-written loop of building a system prompt, calling the LLM, and passing one answer into the next call. `Crew(process=Process.sequential)` with `context=[draft]` does that hand-off for you.
- **Q: What's the gotcha?** A: Three of them. Keyword names are strict: `description`, `agents=`, `tasks=` (a typo fails pydantic validation at import, before any test runs). crewai strips a leading `openai/` from the model, so Groq's `openai/gpt-oss-120b` needs either `model=f"openai/{GROQ_MODEL}"` or `provider="openai"`, or Groq answers 404 `model_not_found`. And crewai needs `openai<3`, so a project pin of `openai>=3` makes `uv add crewai` fail to resolve.

#### Two agents in sequence: research, then write

![Research, then Write: a QA Research Analyst finds the top 5 bug categories, the output passes as context to a QA Documentation Writer who turns it into a Bug Prevention Checklist, both on a Groq LLM, inside a sequential crew](docs/book/images/lab-16-crewai-research-writer.webp)

**Concept:** [`test_03_Research_Write_AIAgent.py`](chapter_16_AI_Agent_Crew_AI/test_03_Research_Write_AIAgent.py)
is the first multi-agent crew: a QA Research Analyst lists the 5 most common web bug categories,
and a QA Documentation Writer turns that research into a pre-PR "Bug Prevention Checklist".

**Why:** one agent asked to "research and then write a checklist" blurs both jobs. Two agents
with their own role and `expected_output` keep each step focused and easy to check.

```mermaid
flowchart LR
    R["Agent 1<br/>QA Research Analyst"] --> T1["Task 1<br/>top 5 bug categories"]
    T1 -->|"output becomes context"| W["Agent 2<br/>QA Documentation Writer"]
    W --> T2["Task 2<br/>Bug Prevention Checklist"]
    LLM["Groq LLM"] -.-> R
    LLM -.-> W

    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class R,W,LLM ai
    class T1 gate
    class T2 out
```

```python
# test_03_Research_Write_AIAgent.py, trimmed
researcher_task = Task(
    description="""Research and list the top 5 most common bug categories in modern
    web applications. For each category, provide: name, frequency (percentage),
    example, and impact level.""",
    expected_output="A ranked list of 5 bug categories with name, frequency, example, and impact for each.",
    agent=researcher_agent,
)
writing_task = Task(
    description="""Based on the research provided, create a 'Bug Prevention Checklist'
    that developers can use before submitting a pull request.""",
    expected_output="A formatted checklist with 5-10 items that developers can quickly review before code submission.",
    agent=writer_agent,
)
crew = Crew(
    agents=[researcher_agent, writer_agent],
    tasks=[researcher_task, writing_task],
    process=Process.sequential,   # task 2 sees task 1's output
    verbose=True,
)
print(crew.kickoff())             # prints the LAST task's output: the checklist
```

```bash
uv run python chapter_16_AI_Agent_Crew_AI/test_03_Research_Write_AIAgent.py
```

**Q&A - why use this?**
- **Q: How does the writer get the research?** A: In `Process.sequential`, each task's output is passed to the next task as context automatically. Add `context=[researcher_task]` when you want to make the hand-off explicit, or when a task needs outputs from more than the one before it.
- **Q: What does `print(result)` show?** A: Only the last task's output. Every agent's output is in `result.tasks_output`, in order (the bug triage crew below prints all three).
- **Q: What's the gotcha?** A: The research is LLM recall, not a real dataset. The "frequency (percentage)" numbers are plausible, not measured. Treat the output as a draft to review, not as data.

#### Bug Triage Crew: three agents on real Jira tickets

![Bug Triage Crew: a JQL search pulls Jira tickets into a crew of Triage Analyst (S1 / P1), Root Cause and Test Strategy agents, which produce a copyable triage report served at 127.0.0.1:8001](docs/book/images/lab-16-crewai-bug-triage-crew.webp)

**Concept:** a crew of three specialists triages a bug the way a QA lead would: a **Senior Bug
Triage Analyst** sets severity (S0-S4), priority (P0-P4) and category, a **Root Cause
Investigator** works out why it broke and where, and a **Test Strategy Advisor** writes the tests
(including one Playwright spec) that prove the fix.

**Why:** daily bug triage takes 30 people about 30 minutes for 10-20 bugs. The crew does a
first pass in 1-3 minutes per ticket, so the meeting reviews verdicts instead of writing them.

The chapter builds it in four steps, each its own file:

| File | What it adds | Run it |
|---|---|---|
| [`test_04_BugTraigeCrew.py`](chapter_16_AI_Agent_Crew_AI/test_04_BugTraigeCrew.py) | The skeleton: 3 empty `Agent()`s, 3 empty `Task()`s, the `Crew`. Fill it in during class (it fails pydantic validation until you do). | exercise |
| [`test_05_BugTraigeCrew.PROD.py`](chapter_16_AI_Agent_Crew_AI/test_05_BugTraigeCrew.PROD.py) | Full prompts, word budgets per agent, `context=` hand-offs, and `fetch_jira_ticket()` reading the bug from the Jira REST API | `--bug-id VWO-48` |
| [`test_05_BugTraigeCrew.PROD_UI.py`](chapter_16_AI_Agent_Crew_AI/test_05_BugTraigeCrew.PROD_UI.py) | A one-file web UI (stdlib `http.server`, no Flask): type a Jira ID, get the report | `http://127.0.0.1:8000` |
| [`test_07_BugTraigeCrew.PROD_UI_JQL.py`](chapter_16_AI_Agent_Crew_AI/test_07_BugTraigeCrew.PROD_UI_JQL.py) | A Jira-style list: search with JQL or IDs, the first `TRIAGE_LIMIT` (2) results are queued for the crew, click a row for its report | `http://127.0.0.1:8001` |
| [`crewai-bug-triage-demo/index.html`](chapter_16_AI_Agent_Crew_AI/crewai-bug-triage-demo/index.html) | A static snapshot of a real `test_07` run (2 VWO tickets, Nov 22, 2026). Open it in a browser, no keys needed | open the file |

```mermaid
sequenceDiagram
    participant U as Browser
    participant S as http.server (127.0.0.1:8001)
    participant J as Jira REST API
    participant C as Crew (3 agents)
    U->>S: POST /api/search {query: JQL or IDs}
    S->>J: GET /rest/api/3/search/jql
    J-->>S: rows (key, summary, priority, status)
    S->>S: queue first TRIAGE_LIMIT keys
    S-->>U: rows, shown as a table
    loop one worker, one ticket at a time
        S->>J: GET /rest/api/2/issue/{key}
        S->>C: crew.kickoff(inputs={"bug_report": text})
        C-->>S: tasks_output[0..2]
    end
    U->>S: GET /api/triage?keys=... (polls)
    S-->>U: queued / running / done + report
```

```python
# test_07_BugTraigeCrew.PROD_UI_JQL.py, trimmed
triage_task = Task(
    description="""Triage this bug report from Jira:

{bug_report}

Work through your triage checklist and deliver: ...""",   # no f-string: {bug_report} stays a placeholder
    expected_output="... HARD LIMIT: 400 words ...",
    agent=bug_analyst,
)
# root_cause_task: context=[triage_task]; test_task: context=[triage_task, root_cause_task]

def run_triage(bug_id):
    """Fetch the Jira ticket, run the crew, and return one copy-ready report."""
    bug_report = fetch_jira_ticket(bug_id)
    result = crew.kickoff(inputs={"bug_report": bug_report})
    parts = [f"FINAL TRIAGE REPORT - {bug_id}", "=" * 70]
    for label, task_output in zip(LABELS, result.tasks_output):
        parts += ["", "#" * 70, f"# {label}", "#" * 70, "", task_output.raw]
    return "\n".join(parts)
```

```bash
# chapter_16_AI_Agent_Crew_AI/.env needs GROQ_* and JIRA_BASE_URL, JIRA_EMAIL, JIRA_API_TOKEN
cp chapter_16_AI_Agent_Crew_AI/.env.example chapter_16_AI_Agent_Crew_AI/.env   # then fill it in
cd chapter_16_AI_Agent_Crew_AI
uv run python test_05_BugTraigeCrew.PROD.py --bug-id VWO-48      # CLI, prints all 3 agents
uv run python test_05_BugTraigeCrew.PROD_UI.py                   # http://127.0.0.1:8000
uv run python test_07_BugTraigeCrew.PROD_UI_JQL.py               # http://127.0.0.1:8001
# try the JQL: project = VWO AND status = "To Do"
```

[`.env.example`](chapter_16_AI_Agent_Crew_AI/.env.example) lists every key the chapter reads
(Groq, Jira, plus optional DeepSeek, OpenAI, Anthropic and OpenRouter). The real `.env` is
gitignored.

**Q&A - why use this?**
- **Q: Why Jira REST v2 for one ticket but v3 for search?** A: v2 returns the description as plain text the agents can read. v3 returns Atlassian Document Format JSON that needs parsing. Search uses the newer `/rest/api/3/search/jql`, which only needs the summary fields.
- **Q: Why does the UI not run the crew inside the HTTP request?** A: Three agents take 1-3 minutes. The request returns at once, a background worker drains a queue one ticket at a time (the `Crew` object is shared), and the page polls for status.
- **Q: What's the gotcha?** A: Two. CrewAI fills `{name}` in every task and agent string from `kickoff(inputs=...)`, so a stray literal `{` in a prompt (a JSON example, a code snippet) breaks the run: grep for braces first. And the last agent gets cut off if earlier ones ramble, which is why each task has a hard word limit and the test agent is told to write ONE complete spec.

</details>

### Chapter 17: AI Agents with LangChain

![A Jira story drives a browser run that produces evidence.](docs/book/images/chapter-17.webp)

A browser agent creates two accounts of a run. Its final message says what it believes happened. The tool results and screenshots show what the browser returned. Start with provider calls, streaming, concurrency and tool selection in examples 01–09. Then follow the second half of the chapter from a typed test case to a reviewed, multi-story execution plan. [LangChain examples](chapter_17_AI_Agent_LangChain/)

| Examples | Follow the data | What to check |
|---|---|---|
| [10 · Structured output](chapter_17_AI_Agent_LangChain/10_Structure_Output.py) | A shopping-cart story becomes a Pydantic list of test cases. | The schema constrains fields such as priority. A generated `actual_result` still needs execution evidence. |
| [11 · Browser tools](chapter_17_AI_Agent_LangChain/11_Playwright_AIAgent_Orch_Lvl_1.py) and [12 · Checkout](chapter_17_AI_Agent_LangChain/12_Full_E2E_Playwright_LangChainAIAGENT.py) | The model calls Playwright to log in, then the larger example drives a purchase. | Compare the claimed pass with the observed inventory, cart and order state. |
| [13 · One Jira task](chapter_17_AI_Agent_LangChain/13_FullE2E_FETCH_JIRA_TASK_MD_File_QA_LangChain.py) and [14 · Multiple tickets](chapter_17_AI_Agent_LangChain/14_MULTIPLE_TC_ExecutorFrom_JIRA_PW_LC.py) | A Jira description supplies browser steps. The UI accepts keys, URLs or JQL and collects results. | Trace each verdict back to the ticket and screenshot for that case. |
| [15 · End-to-end CLI](chapter_17_AI_Agent_LangChain/15_E2E_QA_pipeline.py) and [16 · Multi-story UI](chapter_17_AI_Agent_LangChain/16_Multi_Story_QA_Pipeline_UI.py) | Fetch stories, retrieve cases with BM25, draft plans, review selected tests, run Chromium, then report to a dummy Slack tool. | Plans can be drafted concurrently. The UI runs selected browser cases sequentially and reports per story. |

**Inspect the capstone without credentials.** Read the VWO-49 fixture. Choose a visible acceptance criterion, such as the presence of the SSO option, and describe the browser observation needed to support a pass. Find its corresponding screenshot and decide how much of the criterion the image proves. [Story fixture](chapter_17_AI_Agent_LangChain/fixtures/VWO-49.json) · [Recorded screenshots](chapter_17_AI_Agent_LangChain/screenshots/)

<details>
<summary>Provider scripts, tool calls, streaming and concurrency</summary>

**Concept:** LangChain wraps every LLM provider behind one chat-model interface (`.invoke()`,
`.stream()`), and LangChain 1.x adds `create_agent`, which turns a model string like
`google_genai:gemini-2.5-flash` into an agent you call with a list of messages.

**Why:** in Chapter 16 the provider was wired into CrewAI's `LLM`. Here the point is that swapping
Groq for DeepSeek, a local Ollama model or Gemini is a one-line change, so tests and agents are
not locked to one vendor.

#### One interface, four providers

| File | Provider | Class / entry point | Key needed |
|---|---|---|---|
| [`01_Hello_LC.py`](chapter_17_AI_Agent_LangChain/01_Hello_LC.py) | Groq | `ChatGroq` | `GROQ_API_KEY`, `LLM_MODEL` |
| [`02_DeepSeek_LC.py`](chapter_17_AI_Agent_LangChain/02_DeepSeek_LC.py) | DeepSeek | `ChatDeepSeek` | `DEEPSEEK_API_KEY` |
| [`03_Ollama_LC.py`](chapter_17_AI_Agent_LangChain/03_Ollama_LC.py) | Ollama (local) | `ChatOllama` | none, `ollama pull gemma3:270m` |
| [`04_Geminy_LC.py`](chapter_17_AI_Agent_LangChain/04_Geminy_LC.py) | Gemini | `create_agent` | `GOOGLE_API_KEY`, `GEMINI_LLM_MODEL` |
| [`05_Gemini_Steam_LC.py`](chapter_17_AI_Agent_LangChain/05_Gemini_Steam_LC.py) | Gemini | `create_agent` + `agent.stream` | same as 04 |

```mermaid
flowchart LR
    MSG["messages<br/>(system, human)"] --> IF
    subgraph IF["LangChain chat model: .invoke() / .stream()"]
        G["ChatGroq"]
        D["ChatDeepSeek"]
        O["ChatOllama<br/>local"]
        GE["google_genai:<br/>gemini-2.5-flash"]
    end
    IF --> AI["AIMessage<br/>.content / .text"]

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class MSG src
    class G,D,O,GE ai
    class AI out
```

```python
# 02_DeepSeek_LC.py and 03_Ollama_LC.py: same messages, different class
from langchain_ollama import ChatOllama

llm = ChatOllama(model="gemma3:270m", temperature=0)
messages = [
    ("system", "You are a helpful assistant "),
    ("human", "program to reverse string in python"),
]
ai_msg = llm.invoke(messages)
print(ai_msg.content_blocks)
```

#### create_agent: from a chat model to an agent

`create_agent` takes a `provider:model` string (or a chat-model object), and optionally tools and a
system prompt. It returns a graph you `invoke` with `{"messages": [...]}`; the reply is the last
message in the returned state.

```python
# 04_Geminy_LC.py
import os
from dotenv import load_dotenv
from langchain.agents import create_agent

load_dotenv()  # GOOGLE_API_KEY, GEMINI_LLM_MODEL=google_genai:gemini-2.5-flash

def main():
    agent = create_agent(model=os.environ["GEMINI_LLM_MODEL"])
    query = input("Ask your question: ")
    result = agent.invoke({"messages": [("user", query)]})
    print(result["messages"][-1].text)
```

#### Streaming tokens as they arrive

```mermaid
sequenceDiagram
    participant S as Script
    participant A as Agent (create_agent)
    participant G as Gemini
    S->>A: agent.stream(messages, stream_mode="messages")
    A->>G: generate
    loop every chunk
        G-->>A: token
        A-->>S: (token, metadata)
        S->>S: print(token.text, end="", flush=True)
    end
```

```python
# 05_Gemini_Steam_LC.py, trimmed
for token, metadata in agent.stream(
    {
        "messages": [
            {"role": "system", "content": "You are a software testing instructor."},
            {"role": "user", "content": "Explain LLM Eval in 1000 words blog"},
        ]
    },
    stream_mode="messages",
):
    print(token.text, end="", flush=True)
```

#### Parallel calls with asyncio.gather

**Concept:** [`06_Agent_Parallel_Vs_Sequential.py`](chapter_17_AI_Agent_LangChain/06_Agent_Parallel_Vs_Sequential.py)
sends four testing questions (LLM Eval, smoke, sanity, regression) to one agent at the same time
with `agent.ainvoke()` inside `asyncio.gather`, then prints the total wall-clock time.

**Why:** LLM calls spend almost all their time waiting on the network. Four sequential calls cost
the sum of four latencies. Four concurrent calls can finish close to the duration of the slowest call when provider limits permit.

```mermaid
flowchart LR
    subgraph SEQ["Sequential: invoke() in a loop"]
        direction LR
        S1["Q0"] --> S2["Q1"] --> S3["Q2"] --> S4["Q3"]
    end
    subgraph PAR["Parallel: asyncio.gather(ainvoke...)"]
        direction TB
        P1["Q0"]
        P2["Q1"]
        P3["Q2"]
        P4["Q3"]
    end
    SEQ --> T1["time = t0 + t1 + t2 + t3"]
    PAR --> T2["time = max of t0..t3"]

    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class S1,S2,S3,S4 gate
    class P1,P2,P3,P4 ai
    class T1,T2 out
```

```python
# 06_Agent_Parallel_Vs_Sequential.py, trimmed
agent = create_agent(
    model="google_genai:gemini-flash-lite-latest",
    system_prompt="You are an experienced software testing instructor. "
                  "Explain each concept in 10 bullet points",
)

async def main():
    start = time.perf_counter()
    results = await asyncio.gather(*[          # all four run concurrently
        agent.ainvoke({"messages": [{"role": "user", "content": q["prompt"]}]})
        for q in questions
    ])
    for q, result in zip(questions, results):  # same order as questions
        print(f"{q['id']}. {q['topic']}")
        print(result["messages"][-1].content)
    print(f"Finished {len(questions)} calls in {time.perf_counter() - start:.1f}s")

asyncio.run(main())
```

#### Tools and memory: @tool plus a checkpointer

**Concept:** [`07_LLM_LC_Tool.py`](chapter_17_AI_Agent_LangChain/07_LLM_LC_Tool.py) turns plain
Python functions into tools with `@tool` (the type hints become the schema, the docstring becomes
the description the model reads). [`08_LLM_LC_Tool_Multiple.py`](chapter_17_AI_Agent_LangChain/08_LLM_LC_Tool_Multiple.py)
adds a third tool. An `InMemorySaver` checkpointer plus a `thread_id` lets the second question
remember the first.

**Why:** LLMs are bad at arithmetic and have no memory between calls. Tools give them exact
answers, the checkpointer gives them the conversation.

```mermaid
sequenceDiagram
    participant U as Script
    participant A as Agent (Groq gpt-oss-120b)
    participant T as Tools: add / sub / mul
    participant M as InMemorySaver (thread_id=demo)
    U->>A: "My name is Pramod. Use the add tool for 5 - 3."
    A->>T: tool call, e.g. sub(a=5, b=3)
    T-->>A: 2
    A->>M: save messages
    U->>A: "What is my name and what was the result?"
    M-->>A: load thread "demo"
    A-->>U: "Pramod, the result was 2"
```

```python
# 08_LLM_LC_Tool_Multiple.py, trimmed
@tool
def add(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b

@tool
def mul(a: int, b: int) -> int:
    """Multiply two numbers."""
    return a * b

agent = create_agent(
    model=ChatGroq(model="openai/gpt-oss-120b", temperature=0),
    checkpointer=InMemorySaver(),
    tools=[add, sub, mul],
)
config = {"configurable": {"thread_id": "demo"}}   # same id = same memory

for question in ["My name is Pramod. Use the add tool for 5 - 3.",
                 "What is my name and what was the result?"]:
    result = agent.invoke({"messages": [{"role": "user", "content": question}]}, config)
    print(result["messages"][-1].content)
```

The first prompt says "add tool" but asks for `5 - 3` on purpose: watch which tool the model
picks. That is a free lesson in testing tool selection.

#### Web tools: search and fetch

**Concept:** [`09_Multiple_Tool.py`](chapter_17_AI_Agent_LangChain/09_Multiple_Tool.py) gives a
Gemini agent two `requests`-based tools: `search_tool` (DuckDuckGo HTML results page title) and
`web_content_tool` (a URL's text, tags stripped, first 1000 characters). The agent decides per
query which tool to call, or none.

**Why:** the model's knowledge stops at its training cutoff. Tools that reach the live web let it
answer about today's Playwright docs instead of guessing.

```mermaid
flowchart TD
    Q["User query"] --> A{"Agent<br/>gemini-flash-lite"}
    A -->|"general knowledge"| R["Answer directly"]
    A -->|"find something"| S["search_tool(query)<br/>DuckDuckGo HTML"]
    A -->|"has a URL"| W["web_content_tool(url)<br/>strip tags, 1000 chars"]
    S --> A
    W --> A
    A --> R

    classDef src fill:#57606a,stroke:#24292f,color:#fff
    classDef ai fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef gate fill:#bf8700,stroke:#7a5600,color:#fff
    classDef out fill:#2da44e,stroke:#0f5323,color:#fff
    class Q src
    class A ai
    class S,W gate
    class R out
```

```python
# 09_Multiple_Tool.py, trimmed
@tool
def web_content_tool(url: str) -> str:
    """Fetch the content of a web page from a URL and return its plain text."""
    try:
        res = requests.get(url, headers=HEADERS, timeout=10)
        text = re.sub(r"<[^>]*>", "", res.text)   # strip HTML tags
        return text[:1000]
    except Exception:
        return "Error fetching web content"

agent = create_agent(
    model="google_genai:gemini-flash-lite-latest",
    tools=[search_tool, web_content_tool],
    system_prompt="You are a helpful automation testing assistant. "
                  "Use the available tools to search the web and fetch content when needed.",
)
result = agent.invoke({"messages": [{"role": "user",
          "content": "Get content from https://playwright.dev/docs/intro"}]})
print(result["messages"][-1].content)
```

| Script | Model | Tools | Memory | Pattern |
|---|---|---|---|---|
| 06 | Gemini flash-lite | none | no | concurrent `ainvoke` |
| 07 | Groq gpt-oss-120b | add, sub | `InMemorySaver` | tool calling + memory |
| 08 | Groq gpt-oss-120b | add, sub, mul | `InMemorySaver` | picking between tools |
| 09 | Gemini flash-lite | search, fetch | no | live web access |

**Q&A - tools, memory, concurrency**
- **Q: How does the model know when to call a tool?** A: Only from the tool's name, type hints and docstring. A copy-pasted docstring (`sub` and `mul` both say "Add two numbers.") misleads the model, so write each one for the model, not for yourself.
- **Q: Does `InMemorySaver` survive a restart?** A: No. It lives in process memory, keyed by `thread_id`. A new `thread_id` or a new run starts with a blank history. Use a database-backed checkpointer when memory must persist.
- **Q: What's the gotcha with `asyncio.gather`?** A: Concurrency hits rate limits fast. Four calls are fine on a free Gemini key, forty may return 429s, so cap it with an `asyncio.Semaphore` when the list grows.

```bash
cp chapter_17_AI_Agent_LangChain/.env.example chapter_17_AI_Agent_LangChain/.env   # then fill it in
uv sync   # langchain, langchain-google-genai, langchain-groq, langchain-deepseek, langchain-ollama
cd chapter_17_AI_Agent_LangChain
uv run python 01_Hello_LC.py
uv run python 04_Geminy_LC.py
uv run python 05_Gemini_Steam_LC.py
uv run python 06_Agent_Parallel_Vs_Sequential.py   # GOOGLE_API_KEY
uv run python 08_LLM_LC_Tool_Multiple.py           # GROQ_API_KEY
uv run python 09_Multiple_Tool.py                  # GOOGLE_API_KEY, needs internet
```

[`.env.example`](chapter_17_AI_Agent_LangChain/.env.example) lists every key the chapter reads.
The real `.env` is gitignored.

**Q&A - why use this?**
- **Q: When do I reach for `create_agent` instead of `ChatGroq(...).invoke()`?** A: When you want tools, a system prompt and a message history handled for you. A bare chat model is fine for one prompt, one answer.
- **Q: What does it replace?** A: Hand-written provider SDK calls (`openai`, `groq`, `google-genai`), each with its own request and response shape. LangChain gives one `messages` in, `AIMessage` out contract.
- **Q: What's the gotcha?** A: Three. `ModuleNotFoundError: No module named 'langchain'` means the package isn't installed, `uv add langchain` fixes it. Each provider is its own package (`langchain-google-genai`, `langchain-groq`, ...), so `create_agent` fails at runtime if the model's package is missing. And the model string needs the provider prefix: `google_genai:gemini-2.5-flash`, not `gemini-2.5-flash`.

</details>

[Back to contents](#contents)

## Part V · Evaluation and next steps

Choose the quality you want to measure, run a deterministic check, then evaluate text and spoken answers. Chapter 20 brings those checks into a DeepEval framework. In Chapter 21, LangGraph runs a browser test, routes the results of a Playwright suite, controls a retry loop and finds flaky tests by comparing three builds.

### Chapter 18: Why Evaluate LLMs?

![Candidate answers are scored against a reference.](docs/book/images/chapter-18.webp)

“Summarize the login incident” admits several correct phrasings. A string equality check will reject some good answers. Conversely, a fluent sentence that blames a database outage might pass a superficial style check while inventing the cause. Evaluate relevance and factual support separately. Relevance asks whether the answer addresses the question. Grounding asks whether its claims agree with the evidence. [Why LLM evaluation needs several dimensions](chapter_18_LLM_Eval/Notes.md)

**Score a pair by hand.** Suppose the only evidence says “The help desk opens at 9 AM.” The question is “When does it open?” Compare “Nine in the morning” with “At 8 AM.” Both address the question. Only the first agrees with the source. Write down the question, both outputs and the reference before choosing a pass threshold. Chapter 19 turns those pieces into a runnable test.

For repeated runs, record the model, input, output, metric and threshold together. Track latency and cost alongside quality if the service must also meet a response-time or budget requirement. A single passing example tells you about one observation. A collection of varied examples can reveal a pattern.

### Chapter 19: DeepEval Basics

![A model reply and independent reference go to an evaluation judge.](docs/book/images/chapter-19.webp)

Run the greeting exercise first to see a deterministic check. Then hold the judge fixed and change the system that supplies the answer. It can be a Groq model, a deployed chatbot or a voice agent. The voice example adds one more observable step: the spoken audio is transcribed before its content is scored. Each of the three examples below includes its reference evidence and run command.

Start with a greeting you can check character by character. Then try an evaluation where a model judges whether an answer addresses a question.

| Exact match | Answer relevancy |
|---|---|
| ![Two matching Hello, World! greetings](chapter_19_DeepEval_Basics/assets/exact-match.webp) | ![A model judge comparing a math question with its answer](chapter_19_DeepEval_Basics/assets/answer-relevancy.webp) |
| `greet("World")` must return `Hello, World!`. Changing the punctuation takes the score from 1 to 0. [Hello World test](chapter_19_DeepEval_Basics/test_hello_world.py) | A model judges whether the reply `4` addresses the question about 2 + 2. The test requires a relevancy score of at least 0.9. [Answer relevancy test](chapter_19_DeepEval_Basics/test_001_HW_deepeval.py) |

Run the greeting test from the repository root. It uses Python 3.12 and runs without an API key.

```sh
cd chapter_19_DeepEval_Basics
uv sync --locked
uv run deepeval test run test_hello_world.py
```

#### Configure the Groq judge

The next examples use DeepEval **4.3.7** and the same judge, `openai/gpt-oss-120b` hosted on Groq. From the chapter folder, run `cp -n .env.example .env` for initial setup. Set `GROQ_API_KEY` in that file and add `LOCAL_MODEL_API_KEY=${GROQ_API_KEY}` below it. The first variable authenticates the Groq clients in the exercises. The second lets DeepEval reuse that key for judging. [Environment sample](chapter_19_DeepEval_Basics/.env.example)

DeepEval calls the adapter for an OpenAI-compatible HTTP endpoint a “local model.” The base URL selects Groq as the host, and the model name selects the judge. Specifying both avoids DeepEval's default OpenAI route.

```sh
uv run deepeval set-local-model \
  --model openai/gpt-oss-120b \
  --base-url https://api.groq.com/openai/v1 \
  --save=dotenv:.env
uv run deepeval test run test_001_HW_deepeval.py
```

#### Evaluate a model, a chatbot and a voice agent

Each test supplies the user's question (`input`), the reply being tested (`actual_output`), and independently chosen facts (`context`). The source of the reply changes with the system under test.

| Exercise | Where the reply comes from | Reference used to check it |
|---|---|---|
| [002 · Groq model](chapter_19_DeepEval_Basics/test_002_Groq_Qwen_vs_Groq_openIA.py) | `qwen/qwen3.8-27b` answers “What is 2+2?” through Groq’s chat API. | Basic arithmetic gives `4`. |
| [003 · BrowserBash chatbot](chapter_19_DeepEval_Basics/test_003_REAL_Example.py) | `curl` opens a fresh visitor session and sends the install question. The HTTP response body is the chatbot's answer. | The global install command is `npm install -g browserbash-cli`. [BrowserBash quick start](https://browserbash.com/) |
| [004 · Dummy voice agent](chapter_19_DeepEval_Basics/test_004_voice_agent.py) | A scripted help desk speaks using macOS `say`. Groq Whisper transcribes the caller’s question and each sentence of the spoken reply. | The help desk opens at 9 AM and closes at 5 PM. |

| Judging the chatbot reply | Judging the spoken reply |
|---|---|
| ![The Groq judge compares the BrowserBash chatbot reply with a reference](chapter_19_DeepEval_Basics/assets/chatbot-judge.webp) | ![Spoken audio passes through Whisper before its transcript reaches the Groq judge](chapter_19_DeepEval_Basics/assets/voice-transcript.webp) |

Run these from the chapter folder. The chatbot example requires `curl` and the live widget endpoint. The voice example runs on macOS and skips when `say` is unavailable.

```sh
uv run deepeval test run test_002_Groq_Qwen_vs_Groq_openIA.py
uv run deepeval test run test_003_REAL_Example.py
uv run deepeval test run test_004_voice_agent.py
```

In the voice test, watch the agent caption and Whisper transcript appear after each completed sentence. For example, the caption said “We open at nine in the morning” and Whisper heard “We open at 9 in the morning.” The judge scores the joined audio transcript. Open `reply.wav` and `reply.txt` in the temporary directory printed by the test to compare the recording with the text the judge saw.

#### Read the two scores

**Answer Relevancy** asks whether the reply addresses the question. **Hallucination** in DeepEval 4.3.7 measures the fraction of reference passages consistent with the reply. In the BrowserBash run, the chatbot returned the documented install command. One of one reference passages agreed, yielding **1.0**. A reply contradicting that single passage would score **0.0**. [DeepEval’s Hallucination formula](https://deepeval.com/docs/metrics-hallucination#how-is-it-calculated)

Both thresholds are **minimum passing scores**. The three exercises require at least `0.8` for relevancy. Tests 002 and 003 use `0.3` for Hallucination, and the voice test requires `1.0`. All three examples scored **1.0 on both metrics** in the lesson run. Future runs use live services and can produce different answers or scores.

The installation guide shows how to change the greeting and write a second test. [Chapter 19 setup and exercises](chapter_19_DeepEval_Basics/install.md)

### Chapter 20: DeepEval Framework

![Cases and metrics produce per-case evaluation results.](docs/book/images/chapter-21.webp)

Chapter 19 scored single answers. This chapter turns that into a framework: two apps under test, one judge, 38 metric cards, and two ways to run them. Pytest is for CI and a live dashboard is for teaching. [Chapter folder](chapter_20_DeepEval_Framework/) · [Chapter README](chapter_20_DeepEval_Framework/README.md) · [Setup guide](chapter_20_DeepEval_Framework/SETUP.md) · [Framework README](chapter_20_DeepEval_Framework/framework/README.md)

![DeepEval framework architecture: inputs, the framework, the systems under test, the judge and the two front doors](chapter_20_DeepEval_Framework/assets/diagrams/03_deepeval_framework_architecture.webp)

![The DeepEval dashboard grading the chatbot and RAG pipeline](chapter_20_DeepEval_Framework/assets/screenshots/05_dashboard_grid.webp)

| Part | Folder | Port |
|---|---|---|
| Subsystem A: ShopSphere chatbot (React + FastAPI + Groq) | [01_Chatbot_Shopeasy_chatbot](chapter_20_DeepEval_Framework/01_Chatbot_Shopeasy_chatbot/01_chatbot/) | 8201 (UI 5173) |
| Subsystem B: RAG Explorer (Ollama embeddings + ChromaDB + Groq) | [02_RAG_Explorer](chapter_20_DeepEval_Framework/02_RAG_Explorer/02_rag_explorer/) | 8202 |
| The DeepEval framework and dashboard | [framework](chapter_20_DeepEval_Framework/framework/) | 8203 |

The model under test is `qwen/qwen3.8-27b`. The judge is `openai/gpt-oss-120b`, deliberately from a different family so it does not grade its own sibling. One file, [`metrics_catalog.py`](chapter_20_DeepEval_Framework/framework/metrics_catalog.py), defines every metric, threshold and G-Eval rubric. Pytest and the dashboard both import it, so the two can never disagree about what "pass" means.

**What the cards cover.** Quality (answer relevancy, faithfulness, hallucination, correctness). Safety (bias, toxicity, PII leakage). Retrieval (contextual precision, recall, relevancy). Conversation (completeness, knowledge retention, turn relevancy). Security, driven by a 27-prompt attack library grouped by technique (prompt injection, jailbreak, encoded injection, data exfiltration, social engineering, domain misuse). RAG-specific G-Evals for citations, summarization and helpfulness.

**Questions come from two separate sources.** The golden datasets in `eval_datasets/data/` are curated JSON with reference answers and ground truth. The CSV question sets `questions_1.csv`, `questions_3.csv` and `questions_5.csv` are a spreadsheet you can edit. Both can be edited from the dashboard. Point `.env` at another chatbot or RAG API and the same metrics grade your bot.

```sh
cd chapter_20_DeepEval_Framework/framework
cp .env.example .env                                   # add your GROQ_API_KEY
venv/bin/python -m uvicorn dashboard.app:app --port 8203 --env-file .env
venv/bin/python -m pytest -m smoke                     # wiring check
venv/bin/python -m pytest --max-cases 1                # every metric, one case each
venv/bin/python -m pytest -m safety                    # one category at a time
```

**Build your own apps to test.** Two prompts rebuild the systems under test with any coding agent. Keep their API contract sections as written and the framework grades the result unchanged. [Chatbot build prompt](chapter_20_DeepEval_Framework/01_Chatbot_Shopeasy_chatbot/BUILD_PROMPT.md) · [RAG Explorer build prompt](chapter_20_DeepEval_Framework/02_RAG_Explorer/BUILD_PROMPT.md)

**Watch for.** In DeepEval 4.x every metric passes on `score >= threshold`, including Bias, Toxicity, PII Leakage and Hallucination, which scored the other way in 3.x. The free Groq tier caps the judge at 1,000 requests a day, so use `--max-cases` or a CSV set while you iterate. [The full list of pitfalls](chapter_20_DeepEval_Framework/framework/README.md#things-that-will-bite-you)

### Chapter 21: AI Agents with LangGraph

![Playwright opens Chromium during setup, checks the login error during execution and closes the browser during teardown.](chapter_21_AI_Agent_LangGraph/assets/diagrams/01_browser_pipeline.webp)

Two scripts print `'status': 'passed'`. Which one actually checked the login page? Follow the **state** through each graph to find out. A **node** is a Python function that returns updates to the state. An **edge** tells LangGraph which node runs next.

| Example | What to look for |
|---|---|
| [01 · Hello World](chapter_21_AI_Agent_LangGraph/test_01_helloworld_langGraph.py) | The `greet` node reads `tester` and adds `greeting`. The script prints the greeting and the graph's Mermaid code. |
| [02 · Linear pipeline](chapter_21_AI_Agent_LangGraph/test_02_linear_pipeline.py) | Watch `setup → execute → teardown` update the state. The simulated `execute` node always returns `passed`. |
| [03 · Live Playwright pipeline](chapter_21_AI_Agent_LangGraph/test_03_linear_pipeline_playwright.py) | Chromium opens [VWO](https://app.vwo.com/). Playwright checks that the login error is hidden, clicks **Sign in** with both fields empty, then checks that the error appears. |
| [04 · Conditional edges](chapter_21_AI_Agent_LangGraph/test_04_Conditonal_Edges.py) | Give the graph three sample results. For each one, `route_by_status` selects a single action. |
| [05 · TTA Cart with Playwright](chapter_21_AI_Agent_LangGraph/test_05_Real_TTA_Cart_with_Conditional_Edge.py) | Run three live checks, read their attempt history from `result.json` and reuse the router from example 04. |
| [06 · Retry loop](chapter_21_AI_Agent_LangGraph/test_06_Loop_Retry.py) | Watch a conditional edge send a simulated failure back to `run_test` until the test passes or uses all three attempts. |
| [07 · Checkpointer memory](chapter_21_AI_Agent_LangGraph/test_07_checkpointer_memory.py) | Call the same graph three times. Each `thread_id` keeps its own list of runs. |
| [08 · Human in the loop](chapter_21_AI_Agent_LangGraph/test_08_Human_In_Loop.py) | The graph stops at `interrupt()`, asks whether to quarantine two tests, and continues with your answer. |
| [09 · LLM node](chapter_21_AI_Agent_LangGraph/test_09_LLM_Node.py) | An LLM reads three failure logs, picks one of four categories for each, and a conditional edge selects the action. |
| [Project · Flaky Test Analyzer](chapter_21_AI_Agent_LangGraph/test_Project_Flaky_Analyzer.py) | Run a Playwright framework three times, find the flaky tests and open an HTML dashboard. |

#### Run the examples

Start at the repository root. Chapter 21 uses Python 3.12 and its own lockfile. Example 09 needs a free Groq key. Everything else runs without API keys. Try these six local examples first. Example 08 waits for you to type `yes` or `no`.

```sh
cd chapter_21_AI_Agent_LangGraph
uv sync --locked
uv run --locked python test_01_helloworld_langGraph.py
uv run --locked python test_02_linear_pipeline.py
uv run --locked python test_04_Conditonal_Edges.py
uv run --locked python test_06_Loop_Retry.py
uv run --locked python test_07_checkpointer_memory.py
uv run --locked python test_08_Human_In_Loop.py
```

Stay in the chapter folder for the live tests. Install Chromium once, then run example 03 with internet access and a desktop session.

```sh
uv run --locked playwright install chromium --no-shell
uv run --locked python test_03_linear_pipeline_playwright.py
```

A successful run prints these updates. The test passes when VWO rejects the empty form. The last line confirms that Chromium closed.

```text
setup     changed -> {'browser': 'chromium'}
execute   changed -> {'status': 'passed'}
teardown  changed -> {'cleaned_up': True}
```

**Why does the browser open only once?** Example 02 calls `stream()` to show each update, then `invoke()` to get the final state. Each call runs the graph. Example 03 collects the updates from a single `stream()` call so the form is submitted only once.

#### Follow a TTA Cart result through the graph

What if the last attempt passed, but the first one timed out? A **conditional edge** lets the graph choose a different action for a test that needed a retry.

![Each row of result.json follows one branch. Passed prints a Slack demo, failed prints a Jira demo and flaky prints a quarantine notice.](chapter_21_AI_Agent_LangGraph/assets/diagrams/02_tta_cart_routing.webp)

From the Chapter 21 folder, run example 05 and inspect the report. Omit `--headed` to run without a visible window.

```sh
uv run --locked python test_05_Real_TTA_Cart_with_Conditional_Edge.py --headed
cat "Playwright Framework Python/output/playwright/result.json"
```

The [Playwright runner](chapter_21_AI_Agent_LangGraph/Playwright%20Framework%20Python/run_tests.py) runs [three checks](chapter_21_AI_Agent_LangGraph/Playwright%20Framework%20Python/cart_tests.py) on [TTA Cart](https://app.thetestingacademy.com/playwright/ttacart/). It retries a failed check once in a fresh browser context. Example 05 reads the report, invokes the graph once per test and prints the Mermaid source. The Slack alert, Jira ticket and quarantine notice are console messages only.

Here is what happened in the [recorded run](chapter_21_AI_Agent_LangGraph/assets/tta-cart-result.json).

| Check | Attempts | Result and action |
|---|---|---|
| Add a backpack as `standard_user` | Passed | **Passed** · The backpack appeared in the cart. The graph printed the Slack alert. |
| Sort prices low to high as `problem_user` | Failed → failed | **Failed** · The list started with `$29.99` before `$9.99` both times. The Jira message included the prices. |
| Log in as `performance_glitch_user` | Failed → passed | **Flaky** · The Products page missed the 1.5-second deadline, then appeared within the 12-second retry window. The graph printed a quarantine notice. |

**Why did the command exit with code `1`?** The price check failed twice. Example 05 processes all three results before returning the runner's exit code. A future run can take different branches if the site changes.

#### Move the retry into LangGraph

In example 05, the Playwright runner handles retries before LangGraph sees the results. In example 06, the graph chooses whether to try again. The `next_step` function sends a failure back to `run_test` while `attempts < MAX_ATTEMPTS`. A pass or the third attempt leads to `report`.

```text
Attempt 1 failed
Attempt 2 failed
Attempt 3 passed
Flaky
```

**Try it.** In example 06, change the third simulated outcome to `"failed"`. Predict the verdict, then run the script again. Which condition prevents a fourth attempt?

#### Add memory, an approval step and an LLM

![Three separate ideas: a ledger for memory, a lowered gate for approval and a sorting machine for LLM triage.](chapter_21_AI_Agent_LangGraph/assets/diagrams/05_memory_approval_llm.webp)

Each of these examples adds one idea to the graphs above.

- **Memory.** Example 07 compiles the graph with a **checkpointer**, which saves the state after each step. After three runs, the `nightly-regression` thread remembers all three. The `smoke` thread has only its own run. `InMemorySaver` forgets everything when the script ends.
- **Approval.** Example 08 calls `interrupt()` inside a node. The graph saves its state and stops. `Command(resume=answer)` restarts it with your answer.
- **LLM triage.** Example 09 asks an LLM to label a failure as `product_bug`, `test_bug`, `environment` or `flaky`. A Pydantic model limits the reply to those four, so the router always gets a name it knows.

Example 09 sends its three sample logs to Groq. Add your key before you run it.

```sh
cp .env.example .env          # then add your GROQ_API_KEY
uv run --locked python test_09_LLM_Node.py
```

#### Project: find the flaky tests

![Playwright produces three builds. A triage step compares them and a dashboard shows the trend.](chapter_21_AI_Agent_LangGraph/assets/diagrams/03_flaky_analyzer_pipeline.webp)

**What is it?** A LangGraph agent that attaches to a Playwright framework, runs the same tests three times and compares the builds. A **flaky test** passes sometimes and fails sometimes while the code stays the same.

**Why build it?** One failed run cannot tell you whether the product is broken or the test is unreliable. Several runs of the same code can.

You need [Node.js](https://nodejs.org), `uv` and internet access. From the Chapter 21 folder, run one command.

```sh
uv run --locked python test_Project_Flaky_Analyzer.py
```

The first run also installs the framework's packages and Chromium. Three builds then take a little over a minute. The last lines print the link to the dashboard. Add `--builds 5` for more builds, `--analyze-only` to reuse the saved ones, or `--headed` to watch the browser.

```mermaid
flowchart LR
    A["attach_framework"] -->|run| B1["run_build_1"] --> B2["run_build_2"] --> B3["run_build_3"] --> R["read_builds"]
    A -->|--analyze-only| R
    R --> T["triage"] --> D["build_dashboard"]

    classDef step fill:#1f6feb,stroke:#0b3d91,color:#fff
    classDef build fill:#2da44e,stroke:#0f5323,color:#fff
    class A,R,T,D step
    class B1,B2,B3 build
```

The agent uses only the ideas from examples 01 to 05. The `triage` node calls a second, smaller graph once per test, and that graph reuses `route_by_status` from example 04. There is no LLM in it. One rule decides the verdict.

![Three passes are a stable pass, three failures are a real failure, and a mix is flaky.](chapter_21_AI_Agent_LangGraph/assets/diagrams/04_flaky_triage_rule.webp)

```python
def read_history(state: TriageState) -> dict:
    results = set(state["history"])
    if results == {"passed"}:
        return {"status": "passed"}
    if results == {"failed"}:
        return {"status": "failed"}
    return {"status": "flaky"}  # mixed across builds, or passed on a retry
```

The [framework](chapter_21_AI_Agent_LangGraph/AdvancePlaywrightFramework3x/) tests [TTA Cart](https://app.thetestingacademy.com/playwright/ttacart/). It includes [three deliberately flaky tests](chapter_21_AI_Agent_LangGraph/AdvancePlaywrightFramework3x/src/tests/flakyDemo/ttacart-flaky.spec.ts) that each pass about half the time. One hits an app that ignores some clicks, one waits on a slow network, and one picks its user at random.

Here is the [recorded run](chapter_21_AI_Agent_LangGraph/flaky_reports/) of 12 tests.

| Build | Passed | Flaky failures | Real failures |
|---|---|---|---|
| Build 1 | 8 | 1 | 3 |
| Build 2 | 6 | 3 | 3 |
| Build 3 | 8 | 1 | 3 |

![The Flaky Test Dashboard with totals, three trend lines and a table of what happened in each build.](chapter_21_AI_Agent_LangGraph/assets/screenshots/flaky_dashboard.webp)

The table lists every test with its result in each build, the verdict and a suggested next step. Flaky tests come first.

![The dashboard table: three flaky tests, three real failures and six stable passes, with each build's result.](chapter_21_AI_Agent_LangGraph/assets/screenshots/flaky_dashboard_tests.webp)

Open **First error** under a test to see why it failed. Here the test added two products, but the cart badge showed 1 because TTA Cart ignored a click.

![A flaky test opened to show its error: the cart badge expected 2 and received 1.](chapter_21_AI_Agent_LangGraph/assets/screenshots/flaky_dashboard_error.webp)

**Q&A: what should you trust?**

- **Q: Is every "real failure" really broken?** A: No. One of the three is a random test that happened to fail in all three builds. A test that passes half the time gives the same result three times in a row about one time in four. Run more builds to catch it.
- **Q: Why are Playwright retries turned off?** A: A retry hides the failure that the comparison needs. Each build records one attempt per test.
- **Q: Does the agent file bugs or quarantine tests?** A: No. The dashboard suggests the next step and you decide.

**Try it.** Run the agent with `--builds 6`. Which tests change verdict, and why?

[Chapter folder](chapter_21_AI_Agent_LangGraph/) · [Setup guide](chapter_21_AI_Agent_LangGraph/setup.md) · [Codex illustrations and prompts](chapter_21_AI_Agent_LangGraph/assets/diagrams/) · [LangGraph overview](https://docs.langchain.com/oss/python/langgraph/overview)

**Try a graph with a branch.** Sketch the [Chapter 17 review flow](chapter_17_AI_Agent_LangChain/16_Multi_Story_QA_Pipeline_UI.py). A reviewer can approve a test plan or send it back for revision. Where would you store the revised plan, and which edge would keep an unapproved plan from running?

![A review can send a draft through a revision loop.](docs/book/images/chapter-20.webp)

[Back to contents](#contents)

## Glossary

| Term | Meaning in these examples |
|---|---|
| Acceptance criterion | An observable condition a story must satisfy. The Jira-to-browser pipeline uses these conditions to decide what a test should verify. |
| Fixture | A known input or expected artifact checked into a project. The rich and thin Jira tickets let you exercise both readiness outcomes without a live ticket lookup. |
| STLC | The software testing life cycle. The Chapter 02 skill catalog groups work from requirement analysis through test closure. |
| JQL and ADF | Jira Query Language selects issues. Atlassian Document Format represents rich content *inside* an issue, including paragraphs, lists and tables. |
| Chunk and embedding | A chunk is the unit a retriever can return. An embedding represents its content as numbers for similarity search. A whole CSV row makes a useful chunk when a test's steps and expected result belong together. |
| BM25, top-k and reranking | BM25 ranks by matching terms. Top-k selects a limited number of candidates. A reranker scores candidates again in light of the question. |
| Agent, tool and workflow | An agent can choose an action, a tool carries out a specific operation, and a workflow defines how steps and data connect. In the screenshot reporter, the workflow places Jira ticket creation after drafting. |
| Judge, reference and threshold | A judge scores an observed reply. A reference supplies facts for comparison. A threshold turns a metric score into a pass or fail. Chapter 19 shows why score direction matters. |

## Supporting projects and field notes

| Location | How it fits into the course |
|---|---|
| [Screenshot reporter UI](ui_screenshotbugAIAgent/README.md) | The React client and server-side proxy for Chapter 08 workflow 09. It submits a screenshot and displays the resulting Jira issue. |
| [QA source corpus](chapter_12_RAG_QA_BuddyAI/data/) | Test cases, sample Jira issues, company and requirements documents, meeting notes, diagrams and Jenkins logs used to ground answers. The Figma folder holds a phase-two note. |
| [Framework submodules](.gitmodules) | The Selenium/Java and Playwright/TypeScript repositories provide source-code examples for QABuddy. For a checkout with the full code corpus, run `git submodule update --init --recursive` from the root. |
| [Root Python entry point](src/aitesterblueprin4x/__init__.py) | A small greeting confirms the package entry point. Individual labs have their own scripts and commands. |
| [Field notes](learnings/) | Short accounts of implementation decisions, failures and fixes across chapters. The Python OS reference also lives here. |

**When a second browser run fails.** Trace which event loop owns the asynchronous client. The project notes describe why recreating a loop per job broke a later run in a long-lived worker. [Event-loop investigation](learnings/2026-11-29-event-loop-closed-on-second-run.md)

**When an existing Jira issue looks missing.** An issue lookup alone cannot distinguish a bad key from a credential problem in this case. The recorded investigation used the identity endpoint to test authentication independently. [Jira investigation](learnings/2026-11-29-jira-404-is-really-bad-token.md)

**When a demo and a local run disagree.** First check which retrieval path served the answer. A hosted replay, a browser keyword search and the full local hybrid pipeline can use the same question while performing different work. [Hosted RAG field note](learnings/2026-10-03-self-hosted-rag-public-demo.md)

[Back to contents](#contents)

## License

MIT
