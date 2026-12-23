# Database Schema Specification — CareerLens

**Task:** `CL-14`  
**Owner:** Bekzat Duisenbek (`SE-2417`) — Backend, Architecture, Database  
**Target Engine:** PostgreSQL 16 (Supabase Managed PostgreSQL)  
**Migrations:** Alembic + SQLAlchemy 2.x  
**Status:** Architecture Baseline (Core + Tier 1)

---

## 1. Design Goals & Scope

This schema persists CareerLens user accounts, versioned role competency profiles, skill dependency graphs, curated learning resources, analysis sessions, and optional micro-check calibration records.

Key invariants enforced at the database layer:
1. **Unknown rating != Level 1:** Missing/unfamiliar skills are stored as `(is_unknown = TRUE, current_level = NULL)` and never coerced to `1`.
2. **Immutable published role profiles:** Once a `role_profiles` row transitions to `published`, its fields and linked `role_requirements` cannot be altered or deleted. Edits require inserting a new `version`.
3. **Acyclic prerequisite graph:** `skill_prerequisites` rejects self-loops via `CHECK` and rejects transitive cycles via trigger so roadmap topological sorting always terminates.
4. **Atomic session persistence:** Creating an analysis session writes `analysis_sessions`, `session_ratings`, and `gap_results` in a single transaction.

---

## 2. Entity-Relationship Overview

```mermaid
erDiagram
    users ||--o{ analysis_sessions : owns
    users ||--o{ role_profiles : authors
    users ||--o{ quiz_attempts : takes

    role_profiles ||--|{ role_requirements : defines
    role_profiles ||--o{ analysis_sessions : benchmarks

    skills ||--o{ role_requirements : required_by
    skills ||--o{ skill_prerequisites : depends_on
    skills ||--o{ skill_prerequisites : prerequisite_for
    skills ||--o{ learning_resources : supported_by
    skills ||--o{ session_ratings : rated_in
    skills ||--o{ gap_results : evaluated_in
    skills ||--o{ diagnostic_questions : tested_by
    skills ||--o{ quiz_attempts : verified_in

    analysis_sessions ||--|{ session_ratings : records
    analysis_sessions ||--|{ gap_results : produces
    analysis_sessions ||--o{ quiz_attempts : calibrates
```

---

## 3. Table Catalog

### 3.1 Core Tables (9)

| # | Table | Purpose |
|---|---|---|
| 1 | `users` | Authenticated user accounts and roles (`student`, `admin`). |
| 2 | `role_profiles` | Versioned target career profiles (`slug` + `version`, immutable once `published`). |
| 3 | `skills` | Normalized technical competency catalog. |
| 4 | `role_requirements` | Target proficiency, weight, vacancy provenance, and hours-per-level per role profile. |
| 5 | `skill_prerequisites` | Directed acyclic edges (`skill_id` depends on `prerequisite_skill_id`). |
| 6 | `learning_resources` | Curated study materials mapped to skill and target proficiency band. |
| 7 | `analysis_sessions` | Snapshot header for a user's gap analysis run and optional weekly study budget. |
| 8 | `session_ratings` | Per-skill ratings submitted in a session, including unknown state and evidence metadata. |
| 9 | `gap_results` | Computed gap, priority score, topological order, weekly schedule slot, and calibration flag. |

### 3.2 Tier 1 Micro-Check Tables (2)

| # | Table | Purpose |
|---|---|---|
| 10 | `diagnostic_questions` | Multiple-choice question bank for optional 3–5 question skill micro-checks. |
| 11 | `quiz_attempts` | Recorded micro-check outcomes producing a `verified_level` used to compute `calibration_flag`. |

---

## 4. PostgreSQL DDL Specification

```sql
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- ---------------------------------------------------------------------------
-- 1. users
-- ---------------------------------------------------------------------------
CREATE TABLE users (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email         TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    full_name     TEXT NOT NULL,
    role          TEXT NOT NULL DEFAULT 'student',
    is_active     BOOLEAN NOT NULL DEFAULT TRUE,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at    TIMESTAMPTZ NOT NULL DEFAULT now(),

    CONSTRAINT chk_users_email_lowercase CHECK (email = lower(email)),
    CONSTRAINT chk_users_role CHECK (role IN ('student', 'admin'))
);

-- ---------------------------------------------------------------------------
-- 2. role_profiles (versioned; immutable once published)
-- ---------------------------------------------------------------------------
CREATE TABLE role_profiles (
    id           UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    slug         TEXT NOT NULL,
    version      INTEGER NOT NULL,
    title        TEXT NOT NULL,
    description  TEXT NOT NULL,
    seniority    TEXT NOT NULL,
    status       TEXT NOT NULL DEFAULT 'draft',
    published_at TIMESTAMPTZ NULL,
    created_by   UUID NULL REFERENCES users(id) ON DELETE SET NULL,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now(),

    CONSTRAINT uq_role_profiles_slug_version UNIQUE (slug, version),
    CONSTRAINT chk_role_profiles_slug CHECK (slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$'),
    CONSTRAINT chk_role_profiles_version CHECK (version >= 1),
    CONSTRAINT chk_role_profiles_seniority CHECK (seniority IN ('intern', 'junior', 'middle', 'senior')),
    CONSTRAINT chk_role_profiles_status CHECK (status IN ('draft', 'published', 'archived')),
    CONSTRAINT chk_role_profiles_published_at CHECK (
        (status = 'published' AND published_at IS NOT NULL)
        OR (status <> 'published')
    )
);

-- ---------------------------------------------------------------------------
-- 3. skills
-- ---------------------------------------------------------------------------
CREATE TABLE skills (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    slug        TEXT NOT NULL UNIQUE,
    name        TEXT NOT NULL,
    category    TEXT NOT NULL,
    description TEXT NOT NULL,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),

    CONSTRAINT chk_skills_slug CHECK (slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$')
);

-- ---------------------------------------------------------------------------
-- 4. role_requirements (Core + Tier 1 provenance & scheduling fields)
-- ---------------------------------------------------------------------------
CREATE TABLE role_requirements (
    id                        UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    role_profile_id           UUID NOT NULL REFERENCES role_profiles(id) ON DELETE CASCADE,
    skill_id                  UUID NOT NULL REFERENCES skills(id) ON DELETE RESTRICT,
    required_level            SMALLINT NOT NULL,
    importance_weight         NUMERIC(4, 3) NOT NULL,
    vacancy_sample_size       INTEGER NOT NULL,
    vacancy_hit_count         INTEGER NOT NULL,
    estimated_hours_per_level NUMERIC(5, 1) NOT NULL,

    CONSTRAINT uq_role_requirements_profile_skill UNIQUE (role_profile_id, skill_id),
    CONSTRAINT chk_role_req_level CHECK (required_level BETWEEN 1 AND 5),
    CONSTRAINT chk_role_req_weight CHECK (importance_weight > 0 AND importance_weight <= 1.000),
    CONSTRAINT chk_role_req_vacancy_sample CHECK (vacancy_sample_size > 0),
    CONSTRAINT chk_role_req_vacancy_hits CHECK (
        vacancy_hit_count >= 0 AND vacancy_hit_count <= vacancy_sample_size
    ),
    CONSTRAINT chk_role_req_hours_per_level CHECK (estimated_hours_per_level > 0)
);

-- ---------------------------------------------------------------------------
-- 5. skill_prerequisites (DAG edges; self-loops and cycles prohibited)
-- ---------------------------------------------------------------------------
CREATE TABLE skill_prerequisites (
    skill_id              UUID NOT NULL REFERENCES skills(id) ON DELETE CASCADE,
    prerequisite_skill_id UUID NOT NULL REFERENCES skills(id) ON DELETE CASCADE,

    PRIMARY KEY (skill_id, prerequisite_skill_id),
    CONSTRAINT chk_skill_prereq_no_self_loop CHECK (skill_id <> prerequisite_skill_id)
);

-- ---------------------------------------------------------------------------
-- 6. learning_resources
-- ---------------------------------------------------------------------------
CREATE TABLE learning_resources (
    id               UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    skill_id         UUID NOT NULL REFERENCES skills(id) ON DELETE CASCADE,
    title            TEXT NOT NULL,
    url              TEXT NOT NULL,
    resource_type    TEXT NOT NULL,
    target_min_level SMALLINT NOT NULL,
    target_max_level SMALLINT NOT NULL,
    estimated_hours  NUMERIC(5, 1) NULL,
    is_free          BOOLEAN NOT NULL DEFAULT TRUE,
    created_at       TIMESTAMPTZ NOT NULL DEFAULT now(),

    CONSTRAINT chk_learning_res_url CHECK (url ~ '^https?://'),
    CONSTRAINT chk_learning_res_type CHECK (
        resource_type IN ('documentation', 'course', 'book', 'article', 'project', 'video')
    ),
    CONSTRAINT chk_learning_res_levels CHECK (
        target_min_level BETWEEN 1 AND 5
        AND target_max_level BETWEEN 1 AND 5
        AND target_max_level >= target_min_level
    ),
    CONSTRAINT chk_learning_res_hours CHECK (estimated_hours IS NULL OR estimated_hours > 0)
);

-- ---------------------------------------------------------------------------
-- 7. analysis_sessions (Core + Tier 1 study budget)
-- ---------------------------------------------------------------------------
CREATE TABLE analysis_sessions (
    id                    UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id               UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    role_profile_id       UUID NOT NULL REFERENCES role_profiles(id) ON DELETE RESTRICT,
    scoring_method        TEXT NOT NULL DEFAULT 'weighted_gap_v1',
    hours_per_week        NUMERIC(4, 1) NULL,
    readiness_score       NUMERIC(5, 2) NOT NULL,
    total_estimated_hours NUMERIC(6, 1) NOT NULL DEFAULT 0,
    created_at            TIMESTAMPTZ NOT NULL DEFAULT now(),

    CONSTRAINT chk_sessions_scoring_method CHECK (
        scoring_method IN ('weighted_gap_v1', 'unweighted_gap_v1', 'evidence_adjusted_v1')
    ),
    CONSTRAINT chk_sessions_hours_per_week CHECK (
        hours_per_week IS NULL OR (hours_per_week >= 1.0 AND hours_per_week <= 80.0)
    ),
    CONSTRAINT chk_sessions_readiness CHECK (readiness_score BETWEEN 0.00 AND 100.00),
    CONSTRAINT chk_sessions_total_hours CHECK (total_estimated_hours >= 0)
);

-- ---------------------------------------------------------------------------
-- 8. session_ratings (Core + Tier 1 evidence fields; unknown != level 1)
-- ---------------------------------------------------------------------------
CREATE TABLE session_ratings (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id    UUID NOT NULL REFERENCES analysis_sessions(id) ON DELETE CASCADE,
    skill_id      UUID NOT NULL REFERENCES skills(id) ON DELETE RESTRICT,
    current_level SMALLINT NULL,
    is_unknown    BOOLEAN NOT NULL DEFAULT FALSE,
    evidence_url  TEXT NULL,
    evidence_type TEXT NOT NULL DEFAULT 'self_reported',

    CONSTRAINT uq_session_ratings_session_skill UNIQUE (session_id, skill_id),
    CONSTRAINT chk_session_ratings_unknown_vs_level CHECK (
        (is_unknown = TRUE AND current_level IS NULL)
        OR (is_unknown = FALSE AND current_level BETWEEN 1 AND 5)
    ),
    CONSTRAINT chk_session_ratings_evidence_type CHECK (
        evidence_type IN ('self_reported', 'evidence_linked', 'quiz_checked')
    ),
    CONSTRAINT chk_session_ratings_evidence_url_fmt CHECK (
        evidence_url IS NULL OR evidence_url ~ '^https?://'
    ),
    CONSTRAINT chk_session_ratings_evidence_url_req CHECK (
        evidence_type <> 'evidence_linked' OR evidence_url IS NOT NULL
    )
);

-- ---------------------------------------------------------------------------
-- 9. gap_results (Core + Tier 1 scheduling & calibration fields)
-- ---------------------------------------------------------------------------
CREATE TABLE gap_results (
    id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id              UUID NOT NULL REFERENCES analysis_sessions(id) ON DELETE CASCADE,
    skill_id                UUID NOT NULL REFERENCES skills(id) ON DELETE RESTRICT,
    required_level          SMALLINT NOT NULL,
    effective_current_level SMALLINT NOT NULL,
    gap_value               SMALLINT NOT NULL,
    priority_score          NUMERIC(6, 3) NOT NULL,
    roadmap_order           INTEGER NOT NULL,
    estimated_hours         NUMERIC(6, 1) NOT NULL DEFAULT 0,
    scheduled_week          INTEGER NULL,
    calibration_flag        BOOLEAN NOT NULL DEFAULT FALSE,
    rationale               TEXT NOT NULL,

    CONSTRAINT uq_gap_results_session_skill UNIQUE (session_id, skill_id),
    CONSTRAINT uq_gap_results_session_order UNIQUE (session_id, roadmap_order),
    CONSTRAINT chk_gap_results_required CHECK (required_level BETWEEN 1 AND 5),
    CONSTRAINT chk_gap_results_effective CHECK (effective_current_level BETWEEN 0 AND 5),
    CONSTRAINT chk_gap_results_gap CHECK (gap_value BETWEEN 0 AND 5),
    CONSTRAINT chk_gap_results_priority CHECK (priority_score >= 0),
    CONSTRAINT chk_gap_results_order CHECK (roadmap_order >= 1),
    CONSTRAINT chk_gap_results_hours CHECK (estimated_hours >= 0),
    CONSTRAINT chk_gap_results_scheduled_week CHECK (scheduled_week IS NULL OR scheduled_week >= 1),
    CONSTRAINT chk_gap_results_zero_gap_schedule CHECK (
        gap_value > 0 OR scheduled_week IS NULL
    )
);

-- ---------------------------------------------------------------------------
-- 10. diagnostic_questions (Tier 1 micro-check question bank)
-- ---------------------------------------------------------------------------
CREATE TABLE diagnostic_questions (
    id                   UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    skill_id             UUID NOT NULL REFERENCES skills(id) ON DELETE CASCADE,
    target_level         SMALLINT NOT NULL,
    prompt               TEXT NOT NULL,
    options              JSONB NOT NULL,
    correct_option_index SMALLINT NOT NULL,
    is_active            BOOLEAN NOT NULL DEFAULT TRUE,
    created_at           TIMESTAMPTZ NOT NULL DEFAULT now(),

    CONSTRAINT chk_diag_q_target_level CHECK (target_level BETWEEN 1 AND 5),
    CONSTRAINT chk_diag_q_options_array CHECK (
        jsonb_typeof(options) = 'array' AND jsonb_array_length(options) BETWEEN 2 AND 6
    ),
    CONSTRAINT chk_diag_q_correct_idx CHECK (
        correct_option_index >= 0
        AND correct_option_index < jsonb_array_length(options)
    )
);

-- ---------------------------------------------------------------------------
-- 11. quiz_attempts (Tier 1 micro-check attempts, 3-5 questions per skill)
-- ---------------------------------------------------------------------------
CREATE TABLE quiz_attempts (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    session_id      UUID NULL REFERENCES analysis_sessions(id) ON DELETE SET NULL,
    skill_id        UUID NOT NULL REFERENCES skills(id) ON DELETE RESTRICT,
    questions_asked SMALLINT NOT NULL,
    correct_answers SMALLINT NOT NULL,
    verified_level  SMALLINT NOT NULL,
    answers_payload JSONB NOT NULL,
    completed_at    TIMESTAMPTZ NOT NULL DEFAULT now(),

    CONSTRAINT chk_quiz_questions_asked CHECK (questions_asked BETWEEN 3 AND 5),
    CONSTRAINT chk_quiz_correct_answers CHECK (
        correct_answers >= 0 AND correct_answers <= questions_asked
    ),
    CONSTRAINT chk_quiz_verified_level CHECK (verified_level BETWEEN 1 AND 5),
    CONSTRAINT chk_quiz_answers_array CHECK (jsonb_typeof(answers_payload) = 'array')
);
```

---

## 5. Tier 1 Field Semantics

| Table | Column | Semantics |
|---|---|---|
| `role_requirements` | `vacancy_sample_size` | Number of vacancies audited for this role profile version (denominator for market provenance). |
| `role_requirements` | `vacancy_hit_count` | Number of sampled vacancies requiring this skill (`vacancy_hit_count / vacancy_sample_size` yields empirical coverage). |
| `role_requirements` | `estimated_hours_per_level` | Estimated focused study hours needed to advance one proficiency level on the 1–5 scale. Used to derive `gap_results.estimated_hours = gap_value * estimated_hours_per_level`. |
| `analysis_sessions` | `hours_per_week` | Optional user study budget (1–80 hrs/wk). When present, the scheduler assigns `gap_results.scheduled_week` along topological order. |
| `session_ratings` | `evidence_url` | Optional HTTPS link (GitHub repo, deployed project, certificate) backing a declared rating. Required when `evidence_type = 'evidence_linked'`. |
| `session_ratings` | `evidence_type` | Provenance of the rating: `'self_reported'`, `'evidence_linked'`, or `'quiz_checked'`. Used by `evidence_adjusted_v1` scoring. |
| `gap_results` | `scheduled_week` | 1-indexed target study week computed from cumulative `estimated_hours` and `analysis_sessions.hours_per_week`. `NULL` if no budget was provided or `gap_value = 0`. |
| `gap_results` | `calibration_flag` | `TRUE` when a user's self-reported `current_level` exceeds their latest `quiz_attempts.verified_level` for the same skill by `>= 2` levels (`current_level - verified_level >= 2`). |

---

## 6. Triggers & Constraint Enforcement

### 6.1 Unknown Rating != Level 1

`chk_session_ratings_unknown_vs_level` guarantees that an unknown rating cannot store a numeric level (`current_level` must be `NULL` when `is_unknown = TRUE`) and a known rating must be in `1..5`. During gap computation:
- `is_unknown = TRUE` maps to `effective_current_level = 0`, producing `gap_value = required_level`.
- `is_unknown = FALSE, current_level = 1` maps to `effective_current_level = 1`, producing `gap_value = max(0, required_level - 1)`.

This prevents unassessed or unfamiliar competencies from being silently collapsed into Novice (`1`).

### 6.2 Immutable Published Role Profiles

Published profiles serve as reproducible evaluation baselines for historical `analysis_sessions` and version diffs. The following triggers lock both `role_profiles` and `role_requirements` once `status = 'published'`:

```sql
CREATE OR REPLACE FUNCTION enforce_role_profile_immutability()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'DELETE' THEN
        IF OLD.status IN ('published', 'archived') THEN
            RAISE EXCEPTION 'Cannot delete % role_profile %', OLD.status, OLD.id;
        END IF;
        RETURN OLD;
    END IF;

    IF OLD.status = 'published' THEN
        -- Only allow lifecycle transition: published -> archived
        IF NEW.status = 'archived'
           AND NEW.slug = OLD.slug
           AND NEW.version = OLD.version
           AND NEW.title = OLD.title
           AND NEW.description = OLD.description
           AND NEW.seniority = OLD.seniority
           AND NEW.published_at = OLD.published_at THEN
            RETURN NEW;
        END IF;
        RAISE EXCEPTION 'Published role_profile % is immutable; create a new version instead', OLD.id;
    END IF;

    IF OLD.status = 'archived' THEN
        RAISE EXCEPTION 'Archived role_profile % is immutable', OLD.id;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_role_profiles_immutable
BEFORE UPDATE OR DELETE ON role_profiles
FOR EACH ROW EXECUTE FUNCTION enforce_role_profile_immutability();

CREATE OR REPLACE FUNCTION enforce_role_requirements_immutability()
RETURNS TRIGGER AS $$
DECLARE
    v_status TEXT;
    v_profile_id UUID;
BEGIN
    v_profile_id := COALESCE(NEW.role_profile_id, OLD.role_profile_id);
    SELECT status INTO v_status FROM role_profiles WHERE id = v_profile_id;

    IF v_status IN ('published', 'archived') THEN
        RAISE EXCEPTION 'Cannot modify role_requirements for % role_profile %', v_status, v_profile_id;
    END IF;

    RETURN COALESCE(NEW, OLD);
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_role_requirements_immutable
BEFORE INSERT OR UPDATE OR DELETE ON role_requirements
FOR EACH ROW EXECUTE FUNCTION enforce_role_requirements_immutability();
```

### 6.3 Self-Loop & Cycle Prevention in `skill_prerequisites`

Direct self-loops are rejected by `chk_skill_prereq_no_self_loop`. Transitive cycles (`A -> B -> ... -> A`) are rejected on insert/update with a recursive CTE trigger:

```sql
CREATE OR REPLACE FUNCTION enforce_skill_prerequisites_acyclic()
RETURNS TRIGGER AS $$
BEGIN
    IF EXISTS (
        WITH RECURSIVE ancestors(id) AS (
            SELECT prerequisite_skill_id
            FROM skill_prerequisites
            WHERE skill_id = NEW.prerequisite_skill_id
            UNION
            SELECT sp.prerequisite_skill_id
            FROM skill_prerequisites sp
            JOIN ancestors a ON sp.skill_id = a.id
        )
        SELECT 1 FROM ancestors WHERE id = NEW.skill_id
    ) THEN
        RAISE EXCEPTION 'Cycle detected in skill_prerequisites for (% -> %)',
            NEW.skill_id, NEW.prerequisite_skill_id;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_skill_prerequisites_acyclic
BEFORE INSERT OR UPDATE ON skill_prerequisites
FOR EACH ROW EXECUTE FUNCTION enforce_skill_prerequisites_acyclic();
```

---

## 7. Atomic Analysis Session Write Transaction

`POST /api/v1/analyses` executes all persistence steps inside a single PostgreSQL transaction (`READ COMMITTED`). Because published `role_profiles` and `role_requirements` are immutable, no row lock on catalog tables is needed.

```sql
BEGIN;

-- 1. Verify target profile exists and is published (reject draft/missing)
SELECT id, slug, version
FROM role_profiles
WHERE id = :role_profile_id AND status = 'published';

-- 2. Load requirements, prerequisites, and user's latest quiz_attempts per skill
--    (compute gap_value, priority_score, topological roadmap_order,
--     estimated_hours, scheduled_week, calibration_flag, readiness_score in service layer)

-- 3. Insert session header
INSERT INTO analysis_sessions (
    id, user_id, role_profile_id, scoring_method,
    hours_per_week, readiness_score, total_estimated_hours
) VALUES (...);

-- 4. Bulk insert submitted ratings (enforces unknown != level 1 and evidence constraints)
INSERT INTO session_ratings (
    session_id, skill_id, current_level, is_unknown, evidence_url, evidence_type
) VALUES (...);

-- 5. Optionally attach recent quiz_attempts referenced by this session
UPDATE quiz_attempts
SET session_id = :session_id
WHERE id = ANY(:quiz_attempt_ids)
  AND user_id = :user_id
  AND session_id IS NULL;

-- 6. Bulk insert computed gap results
INSERT INTO gap_results (
    session_id, skill_id, required_level, effective_current_level,
    gap_value, priority_score, roadmap_order, estimated_hours,
    scheduled_week, calibration_flag, rationale
) VALUES (...);

COMMIT;
-- Any constraint violation or service error triggers ROLLBACK with zero partial rows.
```

---

## 8. Indexes

```sql
CREATE INDEX idx_role_profiles_slug_status_ver
    ON role_profiles (slug, status, version DESC);

CREATE INDEX idx_role_requirements_profile
    ON role_requirements (role_profile_id);

CREATE INDEX idx_skill_prerequisites_prereq
    ON skill_prerequisites (prerequisite_skill_id);

CREATE INDEX idx_learning_resources_skill_levels
    ON learning_resources (skill_id, target_min_level, target_max_level);

CREATE INDEX idx_analysis_sessions_user_created
    ON analysis_sessions (user_id, created_at DESC);

CREATE INDEX idx_analysis_sessions_profile
    ON analysis_sessions (role_profile_id);

CREATE INDEX idx_session_ratings_session
    ON session_ratings (session_id);

CREATE INDEX idx_gap_results_session_order
    ON gap_results (session_id, roadmap_order);

CREATE INDEX idx_diagnostic_questions_skill_active
    ON diagnostic_questions (skill_id, target_level)
    WHERE is_active = TRUE;

CREATE INDEX idx_quiz_attempts_user_skill_time
    ON quiz_attempts (user_id, skill_id, completed_at DESC);
```
