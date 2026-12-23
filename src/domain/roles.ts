export type RoleSlug = 'junior-flutter-developer' | 'junior-backend-developer';

export type ScoringMethod =
  | 'weighted_gap_v1'
  | 'unweighted_gap_v1'
  | 'evidence_adjusted_v1';

export type EvidenceType = 'self_reported' | 'evidence_linked' | 'quiz_checked';

export interface LearningResource {
  title: string;
  url: string;
  type: 'documentation' | 'course' | 'project' | 'book';
  estimatedHours: number;
  isFree: boolean;
}

export interface RoleSkillRequirement {
  id: string;
  slug: string;
  name: string;
  category: string;
  requiredLevel: 1 | 2 | 3 | 4 | 5;
  importanceWeight: number;
  vacancySampleSize: number;
  vacancyHitCount: number;
  estimatedHoursPerLevel: number;
  prerequisiteIds: string[];
  resources: LearningResource[];
}

export interface RoleProfile {
  id: string;
  slug: RoleSlug;
  version: number;
  title: string;
  seniority: 'Junior';
  summary: string;
  vacancySampleSize: number;
  skills: RoleSkillRequirement[];
}

export interface SkillRatingInput {
  skillId: string;
  currentLevel: 1 | 2 | 3 | 4 | 5 | null;
  isUnknown: boolean;
  evidenceType: EvidenceType;
  evidenceUrl?: string;
}

export const PROFICIENCY_RUBRIC: ReadonlyArray<{
  level: 1 | 2 | 3 | 4 | 5;
  label: string;
  summary: string;
}> = [
  { level: 1, label: 'Novice', summary: 'Conceptual awareness; requires step-by-step guidance.' },
  { level: 2, label: 'Beginner', summary: 'Completes isolated exercises; struggles with independent design.' },
  { level: 3, label: 'Competent', summary: 'Builds standard features independently to entry-level bar.' },
  { level: 4, label: 'Proficient', summary: 'Handles edge cases, testing, and performance tuning cleanly.' },
  { level: 5, label: 'Advanced', summary: 'Designs architecture, reviews peers, and resolves systemic bottlenecks.' },
];

export const ROLE_PROFILES: ReadonlyArray<RoleProfile> = [
  {
    id: 'role-flutter-v1',
    slug: 'junior-flutter-developer',
    version: 1,
    title: 'Junior Flutter Developer',
    seniority: 'Junior',
    summary:
      'Cross-platform mobile engineering centered on Dart language semantics, widget composition, predictable state management, asynchronous streams, and REST networking.',
    vacancySampleSize: 40,
    skills: [
      {
        id: 'dart_lang',
        slug: 'dart-core',
        name: 'Dart Core & Object-Oriented Design',
        category: 'Language',
        requiredLevel: 4,
        importanceWeight: 0.95,
        vacancySampleSize: 40,
        vacancyHitCount: 39,
        estimatedHoursPerLevel: 8,
        prerequisiteIds: [],
        resources: [
          {
            title: 'Dart Language Tour & Sound Null Safety',
            url: 'https://dart.dev/language',
            type: 'documentation',
            estimatedHours: 8,
            isFree: true,
          },
          {
            title: 'Effective Dart: Design & Usage Guidelines',
            url: 'https://dart.dev/effective-dart',
            type: 'documentation',
            estimatedHours: 6,
            isFree: true,
          },
        ],
      },
      {
        id: 'dart_async',
        slug: 'dart-async',
        name: 'Asynchronous Dart (Futures, Streams, Isolates)',
        category: 'Language',
        requiredLevel: 4,
        importanceWeight: 0.9,
        vacancySampleSize: 40,
        vacancyHitCount: 36,
        estimatedHoursPerLevel: 10,
        prerequisiteIds: ['dart_lang'],
        resources: [
          {
            title: 'Asynchronous Programming: Futures, async, await',
            url: 'https://dart.dev/libraries/async/async-await',
            type: 'documentation',
            estimatedHours: 10,
            isFree: true,
          },
        ],
      },
      {
        id: 'flutter_ui',
        slug: 'flutter-ui',
        name: 'Widget Tree, Layout Constraints & Animations',
        category: 'Framework',
        requiredLevel: 4,
        importanceWeight: 0.85,
        vacancySampleSize: 40,
        vacancyHitCount: 38,
        estimatedHoursPerLevel: 9,
        prerequisiteIds: ['dart_lang'],
        resources: [
          {
            title: 'Understanding Flutter Layout Constraints',
            url: 'https://docs.flutter.dev/ui/layout/constraints',
            type: 'documentation',
            estimatedHours: 8,
            isFree: true,
          },
        ],
      },
      {
        id: 'state_mgmt',
        slug: 'state-management',
        name: 'State Management (Bloc / Riverpod)',
        category: 'Architecture',
        requiredLevel: 4,
        importanceWeight: 0.95,
        vacancySampleSize: 40,
        vacancyHitCount: 37,
        estimatedHoursPerLevel: 12,
        prerequisiteIds: ['dart_async', 'flutter_ui'],
        resources: [
          {
            title: 'Bloc Library Architecture & Core Concepts',
            url: 'https://bloclibrary.dev/architecture/',
            type: 'documentation',
            estimatedHours: 12,
            isFree: true,
          },
        ],
      },
      {
        id: 'rest_api',
        slug: 'rest-networking',
        name: 'REST API Integration, Serialization & Dio',
        category: 'Networking',
        requiredLevel: 3,
        importanceWeight: 0.8,
        vacancySampleSize: 40,
        vacancyHitCount: 35,
        estimatedHoursPerLevel: 8,
        prerequisiteIds: ['dart_async'],
        resources: [
          {
            title: 'Flutter Networking & JSON Serialization Cookbook',
            url: 'https://docs.flutter.dev/cookbook/networking/fetch-data',
            type: 'documentation',
            estimatedHours: 8,
            isFree: true,
          },
        ],
      },
      {
        id: 'clean_arch',
        slug: 'testing-architecture',
        name: 'Layered Architecture & Unit / Widget Testing',
        category: 'Quality',
        requiredLevel: 3,
        importanceWeight: 0.75,
        vacancySampleSize: 40,
        vacancyHitCount: 27,
        estimatedHoursPerLevel: 10,
        prerequisiteIds: ['state_mgmt'],
        resources: [
          {
            title: 'Testing Flutter Apps: Unit, Widget & Integration',
            url: 'https://docs.flutter.dev/testing/overview',
            type: 'documentation',
            estimatedHours: 10,
            isFree: true,
          },
        ],
      },
      {
        id: 'git_flow',
        slug: 'git-collaboration',
        name: 'Git Branching, Rebasing & Code Review',
        category: 'Engineering Practice',
        requiredLevel: 3,
        importanceWeight: 0.7,
        vacancySampleSize: 40,
        vacancyHitCount: 34,
        estimatedHoursPerLevel: 5,
        prerequisiteIds: [],
        resources: [
          {
            title: 'Pro Git Book — Branching & Workflows',
            url: 'https://git-scm.com/book/en/v2',
            type: 'book',
            estimatedHours: 6,
            isFree: true,
          },
        ],
      },
    ],
  },
  {
    id: 'role-backend-v1',
    slug: 'junior-backend-developer',
    version: 1,
    title: 'Junior Backend Developer',
    seniority: 'Junior',
    summary:
      'Server-side engineering focused on Python or Go service architecture, REST API contracts, PostgreSQL schema modeling, automated testing, and container deployment.',
    vacancySampleSize: 45,
    skills: [
      {
        id: 'py_go',
        slug: 'python-core',
        name: 'Python / Go Core Language & Typing',
        category: 'Language',
        requiredLevel: 4,
        importanceWeight: 0.95,
        vacancySampleSize: 45,
        vacancyHitCount: 44,
        estimatedHoursPerLevel: 9,
        prerequisiteIds: [],
        resources: [
          {
            title: 'Python Typing & Data Model Reference',
            url: 'https://docs.python.org/3/library/typing.html',
            type: 'documentation',
            estimatedHours: 9,
            isFree: true,
          },
        ],
      },
      {
        id: 'sql_db',
        slug: 'postgresql-modeling',
        name: 'PostgreSQL Schema Design, Joins & Indexing',
        category: 'Database',
        requiredLevel: 4,
        importanceWeight: 0.92,
        vacancySampleSize: 45,
        vacancyHitCount: 42,
        estimatedHoursPerLevel: 11,
        prerequisiteIds: [],
        resources: [
          {
            title: 'PostgreSQL Official Tutorial & Indexes',
            url: 'https://www.postgresql.org/docs/current/indexes.html',
            type: 'documentation',
            estimatedHours: 11,
            isFree: true,
          },
        ],
      },
      {
        id: 'rest_design',
        slug: 'fastapi-rest',
        name: 'REST API Design, Validation & Auth (FastAPI)',
        category: 'Backend',
        requiredLevel: 4,
        importanceWeight: 0.9,
        vacancySampleSize: 45,
        vacancyHitCount: 41,
        estimatedHoursPerLevel: 10,
        prerequisiteIds: ['py_go', 'sql_db'],
        resources: [
          {
            title: 'FastAPI User Guide: Dependencies & Security',
            url: 'https://fastapi.tiangolo.com/tutorial/security/',
            type: 'documentation',
            estimatedHours: 10,
            isFree: true,
          },
        ],
      },
      {
        id: 'pytest',
        slug: 'automated-testing',
        name: 'Automated API & Unit Testing (Pytest)',
        category: 'Quality',
        requiredLevel: 3,
        importanceWeight: 0.8,
        vacancySampleSize: 45,
        vacancyHitCount: 35,
        estimatedHoursPerLevel: 8,
        prerequisiteIds: ['py_go'],
        resources: [
          {
            title: 'Pytest Fixtures & Parametrized Testing Guide',
            url: 'https://docs.pytest.org/en/stable/how-to/fixtures.html',
            type: 'documentation',
            estimatedHours: 8,
            isFree: true,
          },
        ],
      },
      {
        id: 'docker',
        slug: 'docker-containers',
        name: 'Docker Images, Compose & Environment Config',
        category: 'DevOps',
        requiredLevel: 3,
        importanceWeight: 0.75,
        vacancySampleSize: 45,
        vacancyHitCount: 33,
        estimatedHoursPerLevel: 8,
        prerequisiteIds: ['rest_design'],
        resources: [
          {
            title: 'Docker Compose & Multi-Stage Builds',
            url: 'https://docs.docker.com/build/building/multi-stage/',
            type: 'documentation',
            estimatedHours: 8,
            isFree: true,
          },
        ],
      },
      {
        id: 'git_collab',
        slug: 'git-workflow',
        name: 'Git Version Control & Pull Request Workflow',
        category: 'Engineering Practice',
        requiredLevel: 3,
        importanceWeight: 0.7,
        vacancySampleSize: 45,
        vacancyHitCount: 39,
        estimatedHoursPerLevel: 5,
        prerequisiteIds: [],
        resources: [
          {
            title: 'Git Branching & Code Review Practices',
            url: 'https://git-scm.com/doc',
            type: 'documentation',
            estimatedHours: 5,
            isFree: true,
          },
        ],
      },
    ],
  },
];

export function getDefaultRatingsForRole(
  role: RoleProfile,
  preset: 'student' | 'graduate' = 'student'
): Record<string, SkillRatingInput> {
  const flutterPresets: Record<string, Record<string, 1 | 2 | 3 | 4 | 5 | null>> = {
    student: {
      dart_lang: 2,
      dart_async: 2,
      flutter_ui: 2,
      state_mgmt: 1,
      rest_api: 2,
      clean_arch: null,
      git_flow: 3,
    },
    graduate: {
      dart_lang: 3,
      dart_async: 3,
      flutter_ui: 4,
      state_mgmt: 3,
      rest_api: 3,
      clean_arch: 2,
      git_flow: 4,
    },
  };

  const backendPresets: Record<string, Record<string, 1 | 2 | 3 | 4 | 5 | null>> = {
    student: {
      py_go: 3,
      sql_db: 2,
      rest_design: 2,
      pytest: 1,
      docker: null,
      git_collab: 3,
    },
    graduate: {
      py_go: 4,
      sql_db: 3,
      rest_design: 3,
      pytest: 3,
      docker: 2,
      git_collab: 4,
    },
  };

  const source =
    role.slug === 'junior-flutter-developer'
      ? flutterPresets[preset]
      : backendPresets[preset];

  const ratings: Record<string, SkillRatingInput> = {};
  for (const skill of role.skills) {
    const level = skill.id in source ? source[skill.id] : 2;
    ratings[skill.id] = {
      skillId: skill.id,
      currentLevel: level,
      isUnknown: level === null,
      evidenceType:
        preset === 'graduate' && level !== null && level >= 3
          ? 'evidence_linked'
          : 'self_reported',
    };
  }
  return ratings;
}
