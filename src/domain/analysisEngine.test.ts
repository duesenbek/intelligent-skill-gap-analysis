import test from 'node:test';
import assert from 'node:assert/strict';
import { ROLE_PROFILES, getDefaultRatingsForRole } from './roles';
import { computeGapAnalysis, exportRoadmapMarkdown } from './analysisEngine';

const flutterRole = ROLE_PROFILES.find((r) => r.slug === 'junior-flutter-developer')!;

test('unknown rating is treated as effective level 0, strictly distinct from level 1', () => {
  const ratings = getDefaultRatingsForRole(flutterRole, 'student');
  ratings.clean_arch = {
    skillId: 'clean_arch',
    currentLevel: null,
    isUnknown: true,
    evidenceType: 'self_reported',
  };
  ratings.state_mgmt = {
    skillId: 'state_mgmt',
    currentLevel: 1,
    isUnknown: false,
    evidenceType: 'self_reported',
  };

  const result = computeGapAnalysis(flutterRole, ratings, 'weighted_gap_v1', 10);
  const cleanArch = result.gapsByPriority.find((g) => g.skill.id === 'clean_arch')!;
  const stateMgmt = result.gapsByPriority.find((g) => g.skill.id === 'state_mgmt')!;

  assert.equal(cleanArch.effectiveCurrentLevel, 0);
  assert.equal(cleanArch.gapValue, 3);
  assert.equal(stateMgmt.effectiveCurrentLevel, 1);
  assert.equal(stateMgmt.gapValue, 3);
});

test('roadmap topological sort places prerequisites strictly before dependent skills', () => {
  const ratings = getDefaultRatingsForRole(flutterRole, 'student');
  const result = computeGapAnalysis(flutterRole, ratings, 'weighted_gap_v1', 10);

  const indexOf = (skillId: string) =>
    result.roadmap.findIndex((item) => item.skill.id === skillId);

  // dart_lang -> dart_async -> state_mgmt -> clean_arch
  assert.ok(indexOf('dart_lang') < indexOf('dart_async'));
  assert.ok(indexOf('dart_async') < indexOf('state_mgmt'));
  assert.ok(indexOf('flutter_ui') < indexOf('state_mgmt'));
  assert.ok(indexOf('state_mgmt') < indexOf('clean_arch'));
});

test('scoring methods adjust priority ordering deterministically', () => {
  const ratings = getDefaultRatingsForRole(flutterRole, 'student');
  const weighted = computeGapAnalysis(flutterRole, ratings, 'weighted_gap_v1', 10);
  const unweighted = computeGapAnalysis(flutterRole, ratings, 'unweighted_gap_v1', 10);
  const evidenceAdj = computeGapAnalysis(
    flutterRole,
    ratings,
    'evidence_adjusted_v1',
    10
  );

  const weightedClean = weighted.gapsByPriority.find((g) => g.skill.id === 'clean_arch')!;
  const unweightedClean = unweighted.gapsByPriority.find(
    (g) => g.skill.id === 'clean_arch'
  )!;
  const evidenceClean = evidenceAdj.gapsByPriority.find(
    (g) => g.skill.id === 'clean_arch'
  )!;

  assert.equal(unweightedClean.priorityScore, 3);
  assert.equal(weightedClean.priorityScore, 2.25);
  assert.ok(evidenceClean.priorityScore > weightedClean.priorityScore);
});

test('weekly study budget assigns non-decreasing scheduled weeks and Markdown export includes checklist items', () => {
  const ratings = getDefaultRatingsForRole(flutterRole, 'student');
  const result = computeGapAnalysis(flutterRole, ratings, 'weighted_gap_v1', 12);

  assert.ok(result.totalScheduledWeeks >= 1);
  for (let i = 1; i < result.roadmap.length; i++) {
    assert.ok(
      (result.roadmap[i].scheduledWeek ?? 0) >=
        (result.roadmap[i - 1].scheduledWeek ?? 0)
    );
  }

  const md = exportRoadmapMarkdown(result);
  assert.match(md, /# CareerLens Study Roadmap/);
  assert.match(md, /## Week 1/);
  assert.match(md, /- \[ \] \*\*1\./);
});
