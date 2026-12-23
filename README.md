# CareerLens
## Intelligent Skill Gap Analysis and Personalized Career Recommendations

CareerLens is a diploma project focused on designing and developing a web-based system that helps students and early-career professionals identify skill gaps relative to a target career and create a personalized development roadmap.

### Official Diploma Project Title
**Design and Development of an Intelligent Skill Gap Analysis and Personalized Career Recommendation System**

---

## 1. Problem Statement

Students and early-career professionals may find it difficult to determine which skills they need to develop for a specific professional role. General career advice and lists of job requirements do not always provide a clear, personalized explanation of existing skill gaps or a practical order in which to address them.

CareerLens aims to investigate this problem and develop a system that compares a user's current skills with a defined target-role competency profile and presents actionable recommendations for further development.

The problem statement and proposed requirements will be refined using evidence gathered from potential users, relevant scientific publications, and an analysis of existing solutions.

---

## 2. Target Users

The initial target users are:

- University students preparing for their first professional role.
- Recent graduates entering the job market.
- Early-career professionals planning to improve their competencies or change career direction.

The initial prototype will focus on a limited set of professional roles selected during the requirements and feasibility analysis.

---

## 3. Project Aim

To design, implement, and evaluate a web-based system for identifying skill gaps and generating personalized career-development recommendations based on defined professional competency requirements.

---

## 4. Project Objectives

1. Investigate user needs and the relevance of the identified problem.
2. Review scientific literature and existing career-development and skill-assessment systems.
3. Compare alternative technologies and justify the selected technical approach.
4. Define functional and non-functional requirements and measurable acceptance criteria.
5. Design the system architecture and user experience.
6. Develop a prototype that compares user skills with target-role requirements.
7. Implement a method for identifying skill gaps and prioritizing development needs.
8. Generate a personalized skill-development roadmap.
9. Design and conduct tests to evaluate the system against a defined baseline.

---

## 5. Expected Outcomes

The expected project outcomes are:

- A documented and justified system architecture.
- A web-based prototype for skill gap analysis.
- A structured representation of professional skill requirements.
- A report identifying missing or underdeveloped skills.
- Personalized recommendations for skill development.
- An evaluation report describing the testing methodology, results, and limitations.

These are intended outcomes; their implementation and evaluation will be documented as development progresses.

---

## 6. Project Scope

### Planned MVP Features

- Selection of a target professional role (initial benchmark set: **Junior Backend Developer** and **Junior Flutter Developer**).
- Self-assessment of current skills on a 1–5 rubric (with explicit handling of unanswered skills).
- Comparison of user skills against a versioned competency profile.
- Deterministic weighted skill-gap calculation and prioritization.
- Generation of an ordered, explainable development roadmap.
- Presentation of results through a responsive web interface.
- Automated unit, integration, and acceptance testing of the analysis and API.

### Outside the Initial Scope

Unless the requirements analysis justifies otherwise, the initial MVP will not attempt to provide:

- Comprehensive coverage of every profession.
- Automated resume upload and parsing.
- Guaranteed employment or hiring predictions.
- Automatic integration with external job platforms.
- A separately developed native mobile application.
- Claims of AI accuracy that have not been experimentally validated.

---

## 7. Technology Stack

Selected stack documented in [docs/05-technology-comparison.md](docs/05-technology-comparison.md):

- **Frontend:** React + TypeScript + Vite + Tailwind CSS
- **Backend:** Python + FastAPI
- **Database:** PostgreSQL (local for testing; Supabase Managed PostgreSQL option for hosting)
- **ORM / Migrations:** SQLAlchemy + Alembic (conditional on team adoption during Sprint 2)
- **Skill-Gap Analysis:** Python rules-based calculation
- **Testing:** Pytest
- **Version Control & Task Tracking:** GitHub + YouTrack

The stack is approved; application implementation is scheduled for Sprints 2–3.

---

## 8. Team Members

| Team Member | Academic Group | Main Responsibilities |
|---|---|---|
| Bekzat Duisenbek Daniyaruly | SE-2417 | Technical coordination, repository, architecture, backend API, database, auth, CI/CD, and integration |
| Kuanysh Asaubaev | SE-2409 | Literature review, system/technology comparisons, benchmark role data, gap-calculation core, and evaluation analysis |
| Asylbek Agabekuly | SE-2422 | User research, requirements, UX prototype, React/TS frontend, and usability testing |

Responsibilities may be adjusted by mutual agreement. Each member is expected to contribute identifiable work through their own Git account.

**Supervisor:** Praveen Kumar

---

## 9. Repository Structure

```
intelligent-skill-gap-analysis/
├── README.md
├── .gitignore
├── docs/
│   ├── 01-project-proposal.md
│   ├── 02-relevance-evidence.md
│   ├── 03-literature-review.md
│   ├── 04-existing-systems-comparison.md
│   ├── 05-technology-comparison.md
│   ├── 06-requirements-specification.md
│   ├── 07-architecture/
│   │   ├── README.md
│   │   ├── system-context.md
│   │   ├── use-case.md
│   │   ├── component-diagram.md
│   │   ├── database-schema.md
│   │   └── openapi.yaml
│   ├── 08-verification-and-evaluation.md
│   ├── 09-risk-register.md
│   ├── 10-supervisor-feedback.md
│   └── survey-responses.csv
├── diagrams/
│   ├── README.md
│   ├── src/
│   └── exports/
├── prototype/
│   ├── README.md
│   └── index.html
├── src/                        # React + TypeScript + Vite client (mock data)
│   ├── components/
│   └── domain/                 # Pure gap engine + analysisEngine.test.ts
├── tests/
│   └── README.md
└── config/
    └── .env.example
```

- `docs/` — proposal, research, comparisons, requirements, architecture specs (`database-schema.md`, `openapi.yaml`), evaluation, risks, supervisor log, and anonymized survey data.
- `diagrams/` — editable Mermaid diagrams (`src/`) and SVG exports (`exports/`).
- `prototype/` — standalone clickable HTML prototype and interaction notes.
- `src/` — initial React + TypeScript + Vite frontend client and pure domain gap engine (`analysisEngine.test.ts`) running on local benchmark fixtures.
- `tests/` — testing documentation and future backend/integration tests.
- `config/` — safe configuration examples without credentials.

---

## 10. Project Management

The team uses GitHub for version control and project documentation and YouTrack for task assignment, priorities, estimates, and progress tracking.

Work is linked to YouTrack issues (`CL-*`) via branch names (`CL-XX-short-name`), commits, and pull requests.

- **YouTrack project:** [https://duesenbek.youtrack.cloud/projects/CL/issues](https://duesenbek.youtrack.cloud/projects/CL/issues)
- **Agile board:** [Разработка проекта CareerLens](https://duesenbek.youtrack.cloud/agiles/204-1/218-1)

---

## 11. Current Development Status

**Stage (23 December 2026):** Stage 1 documentation complete (`CL-1`–`CL-11`, tag `prob-period-1`); Sprint 1 backend design tasks `CL-14` (ERD/SQL schema) and `CL-15` (OpenAPI 3.1 contract) merged to `main` (`2c0a9df`).

**Working in `main` right now:**
- Initial **React + TypeScript + Vite** client in `src/` with local role fixtures (`Junior Flutter Developer`, `Junior Backend Developer`), deterministic gap calculation, topological roadmap ordering, and Markdown export (`8abae88`).
- Unit tests for the TypeScript analysis engine (`src/domain/analysisEngine.test.ts`).
- Standalone HTML prototype (`prototype/index.html`).

**Not implemented yet:**
- Python/FastAPI backend service, PostgreSQL migrations/seed, JWT auth, and API integration (scheduled for Sprint 2: `CL-19`–`CL-25`).
- Remaining Sprint 1 items: `CL-12` (this README/scope sync), `CL-13` (supervisor log), `CL-16` (curated role profiles), `CL-17` (gap-algorithm spec), `CL-18` (UI component spec).

---

## 12. Setup and Testing

The application setup and execution instructions will be added after a runnable implementation and its technology stack are established.

Testing instructions, dependencies, configuration requirements, and expected results will be documented alongside the implementation.

---

## 13. Security and Data Protection

- Do not commit passwords, API keys, access tokens, or other secrets.
- Use placeholder values in configuration examples.
- Obtain appropriate permission before publishing interview notes or personal information.
- Document relevant privacy and security requirements during the requirements analysis.

---

## 14. Project Links

- **GitHub Repository:** [https://github.com/duesenbek/intelligent-skill-gap-analysis](https://github.com/duesenbek/intelligent-skill-gap-analysis)
- **YouTrack Project:** [https://duesenbek.youtrack.cloud/projects/CL/issues](https://duesenbek.youtrack.cloud/projects/CL/issues)
- **YouTrack Agile Board:** [https://duesenbek.youtrack.cloud/agiles/204-1/218-1](https://duesenbek.youtrack.cloud/agiles/204-1/218-1)
- **Interactive Prototype:** [prototype/index.html](prototype/index.html)
- **Project Documentation:** Available in the [docs/](docs/) directory.

---

> This README describes the intended project and its current documented status. Planned features must not be interpreted as completed implementation.
