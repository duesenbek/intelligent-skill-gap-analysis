"""Idempotent development seed script for CareerLens.

Run from backend/:
    python -m app.seed

Note: All records inserted here are placeholder development data for local testing
and schema verification prior to loading the finalized research dataset.
"""

from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from typing import TypedDict

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_session_factory
from app.models import (
    DiagnosticQuestion,
    LearningResource,
    RoleProfile,
    RoleRequirement,
    Skill,
    SkillPrerequisite,
)


class SkillSeed(TypedDict):
    slug: str
    name: str
    category: str
    description: str


class RequirementSeed(TypedDict):
    skill_slug: str
    required_level: int
    importance_weight: Decimal
    vacancy_sample_size: int
    vacancy_hit_count: int
    estimated_hours_per_level: Decimal


class RoleProfileSeed(TypedDict):
    slug: str
    version: int
    title: str
    description: str
    seniority: str
    requirements: list[RequirementSeed]


class ResourceSeed(TypedDict):
    skill_slug: str
    title: str
    url: str
    resource_type: str
    target_min_level: int
    target_max_level: int
    estimated_hours: Decimal
    is_free: bool


class QuestionSeed(TypedDict):
    skill_slug: str
    target_level: int
    prompt: str
    options: list[str]
    correct_option_index: int


@dataclass(frozen=True)
class SeedSummary:
    skills_created: int
    prerequisites_created: int
    profiles_published: int
    requirements_created: int
    resources_created: int
    questions_created: int


PLACEHOLDER_SKILLS: list[SkillSeed] = [
    {
        "slug": "python-fundamentals",
        "name": "Python Fundamentals & Typing",
        "category": "Language",
        "description": "[Placeholder] Core Python 3.11+ syntax, type hints, data structures, and virtual environments.",
    },
    {
        "slug": "sql-postgresql",
        "name": "PostgreSQL Schema Design & SQL",
        "category": "Database",
        "description": "[Placeholder] Relational modeling, joins, transactions, constraints, and indexing in PostgreSQL.",
    },
    {
        "slug": "fastapi-rest-apis",
        "name": "FastAPI & REST API Design",
        "category": "Backend",
        "description": "[Placeholder] Building typed REST endpoints, Pydantic validation, status codes, and OpenAPI contracts.",
    },
    {
        "slug": "automated-testing-pytest",
        "name": "Automated Testing with Pytest",
        "category": "Testing",
        "description": "[Placeholder] Unit and integration testing using pytest fixtures and HTTP test clients.",
    },
    {
        "slug": "docker-basics",
        "name": "Docker & Local Containers",
        "category": "DevOps",
        "description": "[Placeholder] Containerizing services with Dockerfiles and docker-compose.",
    },
    {
        "slug": "git-workflow",
        "name": "Git Version Control & Pull Requests",
        "category": "Workflow",
        "description": "[Placeholder] Feature branching, rebasing, conflict resolution, and code review workflow.",
    },
    {
        "slug": "dart-fundamentals",
        "name": "Dart Language & OOP Fundamentals",
        "category": "Language",
        "description": "[Placeholder] Null safety, generics, classes, mixins, and collections in Dart.",
    },
    {
        "slug": "async-dart-streams",
        "name": "Asynchronous Dart (Futures & Streams)",
        "category": "Language",
        "description": "[Placeholder] Handling async/await, Futures, Stream controllers, and error propagation in Dart.",
    },
    {
        "slug": "flutter-widgets-layout",
        "name": "Flutter Widget Tree & Layout",
        "category": "Mobile UI",
        "description": "[Placeholder] Composing stateless/stateful widgets, constraints, responsive layouts, and navigation.",
    },
    {
        "slug": "flutter-state-management",
        "name": "Flutter State Management",
        "category": "Architecture",
        "description": "[Placeholder] Managing predictable UI state with Provider, Riverpod, or Bloc patterns.",
    },
    {
        "slug": "flutter-rest-networking",
        "name": "Flutter REST Networking & Serialization",
        "category": "Networking",
        "description": "[Placeholder] Consuming HTTP APIs, JSON serialization, error states, and retry handling.",
    },
]

# Directed acyclic edges: (skill_slug, prerequisite_skill_slug)
PLACEHOLDER_PREREQUISITES: list[tuple[str, str]] = [
    ("fastapi-rest-apis", "python-fundamentals"),
    ("fastapi-rest-apis", "sql-postgresql"),
    ("automated-testing-pytest", "python-fundamentals"),
    ("docker-basics", "git-workflow"),
    ("async-dart-streams", "dart-fundamentals"),
    ("flutter-widgets-layout", "dart-fundamentals"),
    ("flutter-state-management", "flutter-widgets-layout"),
    ("flutter-rest-networking", "async-dart-streams"),
]

PLACEHOLDER_ROLE_PROFILES: list[RoleProfileSeed] = [
    {
        "slug": "junior-backend-developer",
        "version": 1,
        "title": "Junior Backend Developer",
        "description": "[Placeholder] Entry-level backend engineering profile covering Python, PostgreSQL, FastAPI, testing, Docker, and Git.",
        "seniority": "junior",
        "requirements": [
            {
                "skill_slug": "python-fundamentals",
                "required_level": 4,
                "importance_weight": Decimal("0.950"),
                "vacancy_sample_size": 45,
                "vacancy_hit_count": 43,
                "estimated_hours_per_level": Decimal("10.0"),
            },
            {
                "skill_slug": "sql-postgresql",
                "required_level": 3,
                "importance_weight": Decimal("0.900"),
                "vacancy_sample_size": 45,
                "vacancy_hit_count": 40,
                "estimated_hours_per_level": Decimal("9.0"),
            },
            {
                "skill_slug": "fastapi-rest-apis",
                "required_level": 3,
                "importance_weight": Decimal("0.920"),
                "vacancy_sample_size": 45,
                "vacancy_hit_count": 39,
                "estimated_hours_per_level": Decimal("10.0"),
            },
            {
                "skill_slug": "automated-testing-pytest",
                "required_level": 3,
                "importance_weight": Decimal("0.780"),
                "vacancy_sample_size": 45,
                "vacancy_hit_count": 31,
                "estimated_hours_per_level": Decimal("7.5"),
            },
            {
                "skill_slug": "docker-basics",
                "required_level": 2,
                "importance_weight": Decimal("0.720"),
                "vacancy_sample_size": 45,
                "vacancy_hit_count": 29,
                "estimated_hours_per_level": Decimal("6.0"),
            },
            {
                "skill_slug": "git-workflow",
                "required_level": 3,
                "importance_weight": Decimal("0.850"),
                "vacancy_sample_size": 45,
                "vacancy_hit_count": 42,
                "estimated_hours_per_level": Decimal("4.5"),
            },
        ],
    },
    {
        "slug": "junior-flutter-developer",
        "version": 1,
        "title": "Junior Flutter Developer",
        "description": "[Placeholder] Entry-level cross-platform mobile profile covering Dart, async streams, Flutter layouts, state management, networking, and Git.",
        "seniority": "junior",
        "requirements": [
            {
                "skill_slug": "dart-fundamentals",
                "required_level": 4,
                "importance_weight": Decimal("0.950"),
                "vacancy_sample_size": 40,
                "vacancy_hit_count": 39,
                "estimated_hours_per_level": Decimal("9.0"),
            },
            {
                "skill_slug": "async-dart-streams",
                "required_level": 3,
                "importance_weight": Decimal("0.880"),
                "vacancy_sample_size": 40,
                "vacancy_hit_count": 35,
                "estimated_hours_per_level": Decimal("8.0"),
            },
            {
                "skill_slug": "flutter-widgets-layout",
                "required_level": 4,
                "importance_weight": Decimal("0.940"),
                "vacancy_sample_size": 40,
                "vacancy_hit_count": 38,
                "estimated_hours_per_level": Decimal("10.0"),
            },
            {
                "skill_slug": "flutter-state-management",
                "required_level": 3,
                "importance_weight": Decimal("0.910"),
                "vacancy_sample_size": 40,
                "vacancy_hit_count": 36,
                "estimated_hours_per_level": Decimal("11.0"),
            },
            {
                "skill_slug": "flutter-rest-networking",
                "required_level": 3,
                "importance_weight": Decimal("0.860"),
                "vacancy_sample_size": 40,
                "vacancy_hit_count": 34,
                "estimated_hours_per_level": Decimal("7.5"),
            },
            {
                "skill_slug": "git-workflow",
                "required_level": 3,
                "importance_weight": Decimal("0.800"),
                "vacancy_sample_size": 40,
                "vacancy_hit_count": 36,
                "estimated_hours_per_level": Decimal("4.5"),
            },
        ],
    },
]

PLACEHOLDER_RESOURCES: list[ResourceSeed] = [
    {
        "skill_slug": "python-fundamentals",
        "title": "[Placeholder] Official Python 3 Tutorial",
        "url": "https://docs.python.org/3/tutorial/",
        "resource_type": "documentation",
        "target_min_level": 1,
        "target_max_level": 3,
        "estimated_hours": Decimal("12.0"),
        "is_free": True,
    },
    {
        "skill_slug": "sql-postgresql",
        "title": "[Placeholder] PostgreSQL 16 Official Documentation — SQL Tutorial",
        "url": "https://www.postgresql.org/docs/16/tutorial.html",
        "resource_type": "documentation",
        "target_min_level": 1,
        "target_max_level": 3,
        "estimated_hours": Decimal("10.0"),
        "is_free": True,
    },
    {
        "skill_slug": "fastapi-rest-apis",
        "title": "[Placeholder] FastAPI User Guide",
        "url": "https://fastapi.tiangolo.com/tutorial/",
        "resource_type": "documentation",
        "target_min_level": 1,
        "target_max_level": 4,
        "estimated_hours": Decimal("14.0"),
        "is_free": True,
    },
    {
        "skill_slug": "automated-testing-pytest",
        "title": "[Placeholder] Pytest Getting Started Guide",
        "url": "https://docs.pytest.org/en/stable/getting-started.html",
        "resource_type": "documentation",
        "target_min_level": 1,
        "target_max_level": 3,
        "estimated_hours": Decimal("6.0"),
        "is_free": True,
    },
    {
        "skill_slug": "docker-basics",
        "title": "[Placeholder] Docker Get Started Workshop",
        "url": "https://docs.docker.com/get-started/",
        "resource_type": "course",
        "target_min_level": 1,
        "target_max_level": 3,
        "estimated_hours": Decimal("6.0"),
        "is_free": True,
    },
    {
        "skill_slug": "git-workflow",
        "title": "[Placeholder] Pro Git Book (Branches & Workflows)",
        "url": "https://git-scm.com/book/en/v2",
        "resource_type": "book",
        "target_min_level": 1,
        "target_max_level": 4,
        "estimated_hours": Decimal("5.0"),
        "is_free": True,
    },
    {
        "skill_slug": "dart-fundamentals",
        "title": "[Placeholder] Dart Language Tour",
        "url": "https://dart.dev/language",
        "resource_type": "documentation",
        "target_min_level": 1,
        "target_max_level": 4,
        "estimated_hours": Decimal("10.0"),
        "is_free": True,
    },
    {
        "skill_slug": "async-dart-streams",
        "title": "[Placeholder] Asynchronous Programming: Futures, async, await",
        "url": "https://dart.dev/libraries/async/async-await",
        "resource_type": "documentation",
        "target_min_level": 2,
        "target_max_level": 4,
        "estimated_hours": Decimal("7.0"),
        "is_free": True,
    },
    {
        "skill_slug": "flutter-widgets-layout",
        "title": "[Placeholder] Flutter Layouts & Constraints Guide",
        "url": "https://docs.flutter.dev/ui/layout/constraints",
        "resource_type": "documentation",
        "target_min_level": 1,
        "target_max_level": 4,
        "estimated_hours": Decimal("9.0"),
        "is_free": True,
    },
    {
        "skill_slug": "flutter-state-management",
        "title": "[Placeholder] Flutter State Management Overview",
        "url": "https://docs.flutter.dev/data-and-backend/state-mgmt/intro",
        "resource_type": "documentation",
        "target_min_level": 2,
        "target_max_level": 4,
        "estimated_hours": Decimal("8.0"),
        "is_free": True,
    },
    {
        "skill_slug": "flutter-rest-networking",
        "title": "[Placeholder] Fetch Data from the Internet in Flutter",
        "url": "https://docs.flutter.dev/cookbook/networking/fetch-data",
        "resource_type": "article",
        "target_min_level": 2,
        "target_max_level": 3,
        "estimated_hours": Decimal("5.0"),
        "is_free": True,
    },
]

PLACEHOLDER_QUESTIONS: list[QuestionSeed] = [
    {
        "skill_slug": "sql-postgresql",
        "target_level": 3,
        "prompt": "[Placeholder] Which constraint prevents duplicate (role_profile_id, skill_id) pairs in PostgreSQL?",
        "options": [
            "FOREIGN KEY",
            "UNIQUE (role_profile_id, skill_id)",
            "NOT NULL",
            "CHECK (role_profile_id <> skill_id)",
        ],
        "correct_option_index": 1,
    },
    {
        "skill_slug": "sql-postgresql",
        "target_level": 2,
        "prompt": "[Placeholder] Which SQL clause filters grouped aggregate results?",
        "options": ["WHERE", "ORDER BY", "HAVING", "DISTINCT"],
        "correct_option_index": 2,
    },
    {
        "skill_slug": "fastapi-rest-apis",
        "target_level": 3,
        "prompt": "[Placeholder] Which HTTP status code should FastAPI return when request body validation fails?",
        "options": ["400 Bad Request", "401 Unauthorized", "409 Conflict", "422 Unprocessable Entity"],
        "correct_option_index": 3,
    },
    {
        "skill_slug": "python-fundamentals",
        "target_level": 3,
        "prompt": "[Placeholder] Why should mutable default arguments like def f(items=[]) be avoided in Python?",
        "options": [
            "Lists are not hashable",
            "The default list is evaluated once at function definition and shared across calls",
            "Python 3.11 forbids list defaults",
            "It causes a SyntaxError under mypy",
        ],
        "correct_option_index": 1,
    },
    {
        "skill_slug": "dart-fundamentals",
        "target_level": 3,
        "prompt": "[Placeholder] In Dart null safety, what does the late keyword guarantee?",
        "options": [
            "The variable is always nullable",
            "Initialization is deferred until first read and must occur before use",
            "The variable is compile-time constant",
            "The variable runs on a background isolate",
        ],
        "correct_option_index": 1,
    },
    {
        "skill_slug": "flutter-widgets-layout",
        "target_level": 3,
        "prompt": "[Placeholder] What is the core layout rule in Flutter's BoxConstraints protocol?",
        "options": [
            "Sizes go down, constraints go up",
            "Constraints go down, sizes go up, parent sets position",
            "Children always size themselves to screen width",
            "Only RenderSliver widgets use constraints",
        ],
        "correct_option_index": 1,
    },
]


def seed_database(session: Session) -> SeedSummary:
    skills_created = 0
    prerequisites_created = 0
    profiles_published = 0
    requirements_created = 0
    resources_created = 0
    questions_created = 0

    # 1. Upsert skills by slug
    existing_skills = {
        skill.slug: skill for skill in session.scalars(select(Skill)).all()
    }
    for skill_data in PLACEHOLDER_SKILLS:
        if skill_data["slug"] not in existing_skills:
            skill = Skill(**skill_data)
            session.add(skill)
            session.flush()
            existing_skills[skill.slug] = skill
            skills_created += 1

    # 2. Ensure acyclic prerequisite edges
    existing_edges = set(
        session.execute(
            select(SkillPrerequisite.skill_id, SkillPrerequisite.prerequisite_skill_id)
        ).all()
    )
    for skill_slug, prereq_slug in PLACEHOLDER_PREREQUISITES:
        skill_id = existing_skills[skill_slug].id
        prereq_id = existing_skills[prereq_slug].id
        if (skill_id, prereq_id) not in existing_edges:
            session.add(
                SkillPrerequisite(skill_id=skill_id, prerequisite_skill_id=prereq_id)
            )
            existing_edges.add((skill_id, prereq_id))
            prerequisites_created += 1
    session.flush()

    # 3. Ensure versioned role_profiles (insert as draft -> add requirements -> publish)
    for profile_data in PLACEHOLDER_ROLE_PROFILES:
        profile = session.scalar(
            select(RoleProfile).where(
                RoleProfile.slug == profile_data["slug"],
                RoleProfile.version == profile_data["version"],
            )
        )
        if profile is not None and profile.status in ("published", "archived"):
            # Published/archived profiles are immutable per DB trigger; skip safely.
            continue

        if profile is None:
            profile = RoleProfile(
                slug=profile_data["slug"],
                version=profile_data["version"],
                title=profile_data["title"],
                description=profile_data["description"],
                seniority=profile_data["seniority"],
                status="draft",
                published_at=None,
            )
            session.add(profile)
            session.flush()

        existing_req_skill_ids = set(
            session.scalars(
                select(RoleRequirement.skill_id).where(
                    RoleRequirement.role_profile_id == profile.id
                )
            ).all()
        )
        for req in profile_data["requirements"]:
            skill_id = existing_skills[req["skill_slug"]].id
            if skill_id not in existing_req_skill_ids:
                session.add(
                    RoleRequirement(
                        role_profile_id=profile.id,
                        skill_id=skill_id,
                        required_level=req["required_level"],
                        importance_weight=req["importance_weight"],
                        vacancy_sample_size=req["vacancy_sample_size"],
                        vacancy_hit_count=req["vacancy_hit_count"],
                        estimated_hours_per_level=req["estimated_hours_per_level"],
                    )
                )
                requirements_created += 1
        session.flush()

        profile.status = "published"
        profile.published_at = datetime.now(timezone.utc)
        session.flush()
        profiles_published += 1

    # 4. Ensure learning resources (idempotent by skill_id + url)
    existing_resources = set(
        session.execute(select(LearningResource.skill_id, LearningResource.url)).all()
    )
    for res in PLACEHOLDER_RESOURCES:
        skill_id = existing_skills[res["skill_slug"]].id
        if (skill_id, res["url"]) not in existing_resources:
            session.add(
                LearningResource(
                    skill_id=skill_id,
                    title=res["title"],
                    url=res["url"],
                    resource_type=res["resource_type"],
                    target_min_level=res["target_min_level"],
                    target_max_level=res["target_max_level"],
                    estimated_hours=res["estimated_hours"],
                    is_free=res["is_free"],
                )
            )
            existing_resources.add((skill_id, res["url"]))
            resources_created += 1

    # 5. Ensure diagnostic questions (idempotent by skill_id + prompt)
    existing_questions = set(
        session.execute(
            select(DiagnosticQuestion.skill_id, DiagnosticQuestion.prompt)
        ).all()
    )
    for question in PLACEHOLDER_QUESTIONS:
        skill_id = existing_skills[question["skill_slug"]].id
        if (skill_id, question["prompt"]) not in existing_questions:
            session.add(
                DiagnosticQuestion(
                    skill_id=skill_id,
                    target_level=question["target_level"],
                    prompt=question["prompt"],
                    options=question["options"],
                    correct_option_index=question["correct_option_index"],
                    is_active=True,
                )
            )
            existing_questions.add((skill_id, question["prompt"]))
            questions_created += 1

    session.commit()
    return SeedSummary(
        skills_created=skills_created,
        prerequisites_created=prerequisites_created,
        profiles_published=profiles_published,
        requirements_created=requirements_created,
        resources_created=resources_created,
        questions_created=questions_created,
    )


def main() -> None:
    session_factory = get_session_factory()
    with session_factory() as session:
        summary = seed_database(session)
    print(
        "Seed complete: "
        f"skills={summary.skills_created}, "
        f"prerequisites={summary.prerequisites_created}, "
        f"profiles_published={summary.profiles_published}, "
        f"requirements={summary.requirements_created}, "
        f"resources={summary.resources_created}, "
        f"questions={summary.questions_created}"
    )


if __name__ == "__main__":
    main()
