import type {
  EvidenceType,
  RoleProfile,
  RoleSkillRequirement,
  ScoringMethod,
  SkillRatingInput,
} from './roles';

export type GapSeverity = 'critical' | 'moderate' | 'satisfied';

export interface ComputedGapItem {
  skill: RoleSkillRequirement;
  currentLevel: 1 | 2 | 3 | 4 | 5 | null;
  effectiveCurrentLevel: number;
  isUnknown: boolean;
  evidenceType: EvidenceType;
  gapValue: number;
  priorityScore: number;
  severity: GapSeverity;
  estimatedHours: number;
  roadmapOrder: number;
  scheduledWeek: number | null;
  rationale: string;
}

export interface AnalysisResult {
  role: RoleProfile;
  scoringMethod: ScoringMethod;
  hoursPerWeek: number | null;
  readinessScore: number;
  criticalGapCount: number;
  moderateGapCount: number;
  satisfiedCount: number;
  totalEstimatedHours: number;
  totalScheduledWeeks: number;
  gapsByPriority: ComputedGapItem[];
  roadmap: ComputedGapItem[];
}

function roundTo(value: number, decimals: number): number {
  const factor = Math.pow(10, decimals);
  return Math.round(value * factor) / factor;
}

function getEvidenceMultiplier(evidenceType: EvidenceType, isUnknown: boolean): number {
  if (isUnknown) return 1.15;
  switch (evidenceType) {
    case 'self_reported':
      return 1.1;
    case 'evidence_linked':
      return 1.0;
    case 'quiz_checked':
      return 0.95;
  }
}

function buildRationale(
  skill: RoleSkillRequirement,
  gapValue: number,
  priorityScore: number,
  scoringMethod: ScoringMethod,
  isUnknown: boolean,
  evidenceType: EvidenceType
): string {
  if (gapValue === 0) {
    return `Meets benchmark level ${skill.requiredLevel}/5.`;
  }

  const coveragePct = Math.round(
    (skill.vacancyHitCount / skill.vacancySampleSize) * 100
  );
  const unknownNote = isUnknown ? ' (unassessed; treated as level 0)' : '';

  if (scoringMethod === 'unweighted_gap_v1') {
    return `Gap ${gapValue}${unknownNote} = priority ${priorityScore.toFixed(2)} (unweighted). Appears in ${skill.vacancyHitCount}/${skill.vacancySampleSize} vacancies (${coveragePct}%).`;
  }

  if (scoringMethod === 'evidence_adjusted_v1') {
    const mult = getEvidenceMultiplier(evidenceType, isUnknown);
    return `Gap ${gapValue}${unknownNote} × weight ${skill.importanceWeight.toFixed(2)} × evidence factor ${mult.toFixed(2)} = priority ${priorityScore.toFixed(2)}. Appears in ${skill.vacancyHitCount}/${skill.vacancySampleSize} vacancies (${coveragePct}%).`;
  }

  return `Gap ${gapValue}${unknownNote} × market weight ${skill.importanceWeight.toFixed(2)} = priority ${priorityScore.toFixed(2)}. Appears in ${skill.vacancyHitCount}/${skill.vacancySampleSize} vacancies (${coveragePct}%).`;
}

/**
 * Computes deterministic skill gaps, priority scores, Kahn topological DAG roadmap order,
 * and optional weekly study scheduling.
 */
export function computeGapAnalysis(
  role: RoleProfile,
  ratingsBySkillId: Record<string, SkillRatingInput>,
  scoringMethod: ScoringMethod = 'weighted_gap_v1',
  hoursPerWeek: number | null = 10
): AnalysisResult {
  let totalRequired = 0;
  let totalAchieved = 0;

  const rawItems: ComputedGapItem[] = role.skills.map((skill) => {
    const rating = ratingsBySkillId[skill.id];
    const isUnknown = rating ? rating.isUnknown || rating.currentLevel === null : true;
    const currentLevel = isUnknown ? null : rating.currentLevel;
    const effectiveCurrentLevel = isUnknown ? 0 : (currentLevel ?? 0);
    const evidenceType: EvidenceType = rating?.evidenceType ?? 'self_reported';

    totalRequired += skill.requiredLevel;
    totalAchieved += Math.min(effectiveCurrentLevel, skill.requiredLevel);

    const gapValue = Math.max(0, skill.requiredLevel - effectiveCurrentLevel);
    const rawPriority =
      scoringMethod === 'unweighted_gap_v1'
        ? gapValue
        : scoringMethod === 'evidence_adjusted_v1'
          ? gapValue *
            skill.importanceWeight *
            getEvidenceMultiplier(evidenceType, isUnknown)
          : gapValue * skill.importanceWeight;

    const priorityScore = roundTo(rawPriority, 3);
    const severity: GapSeverity =
      gapValue >= 2 ? 'critical' : gapValue === 1 ? 'moderate' : 'satisfied';
    const estimatedHours = roundTo(gapValue * skill.estimatedHoursPerLevel, 1);

    return {
      skill,
      currentLevel,
      effectiveCurrentLevel,
      isUnknown,
      evidenceType,
      gapValue,
      priorityScore,
      severity,
      estimatedHours,
      roadmapOrder: 0,
      scheduledWeek: null,
      rationale: buildRationale(
        skill,
        gapValue,
        priorityScore,
        scoringMethod,
        isUnknown,
        evidenceType
      ),
    };
  });

  const gapsByPriority = [...rawItems].sort((a, b) => {
    if (b.priorityScore !== a.priorityScore) return b.priorityScore - a.priorityScore;
    if (b.gapValue !== a.gapValue) return b.gapValue - a.gapValue;
    return a.skill.name.localeCompare(b.skill.name);
  });

  // Topological sort (Kahn's algorithm) over skills with gapValue > 0,
  // breaking ties by highest priorityScore first.
  const pendingItems = rawItems.filter((item) => item.gapValue > 0);
  const pendingMap = new Map(pendingItems.map((item) => [item.skill.id, item]));
  const inDegree = new Map<string, number>();
  const dependents = new Map<string, string[]>();

  for (const item of pendingItems) {
    inDegree.set(item.skill.id, 0);
    dependents.set(item.skill.id, []);
  }

  for (const item of pendingItems) {
    for (const prereqId of item.skill.prerequisiteIds) {
      if (pendingMap.has(prereqId) && prereqId !== item.skill.id) {
        inDegree.set(item.skill.id, (inDegree.get(item.skill.id) ?? 0) + 1);
        dependents.get(prereqId)!.push(item.skill.id);
      }
    }
  }

  const ready: ComputedGapItem[] = [];
  for (const [skillId, degree] of inDegree.entries()) {
    if (degree === 0) {
      ready.push(pendingMap.get(skillId)!);
    }
  }

  const sortReadyQueue = (queue: ComputedGapItem[]) =>
    queue.sort((a, b) => {
      if (b.priorityScore !== a.priorityScore) return b.priorityScore - a.priorityScore;
      return a.skill.name.localeCompare(b.skill.name);
    });

  const orderedRoadmap: ComputedGapItem[] = [];
  while (ready.length > 0) {
    sortReadyQueue(ready);
    const next = ready.shift()!;
    orderedRoadmap.push(next);

    for (const depId of dependents.get(next.skill.id) ?? []) {
      const updated = (inDegree.get(depId) ?? 1) - 1;
      inDegree.set(depId, updated);
      if (updated === 0) {
        ready.push(pendingMap.get(depId)!);
      }
    }
  }

  // Fallback safeguard if malformed data contained a cycle
  if (orderedRoadmap.length < pendingItems.length) {
    const visited = new Set(orderedRoadmap.map((i) => i.skill.id));
    for (const item of gapsByPriority) {
      if (item.gapValue > 0 && !visited.has(item.skill.id)) {
        orderedRoadmap.push(item);
      }
    }
  }

  // Assign roadmapOrder and weekly schedule
  let cumulativeHours = 0;
  let maxWeek = 0;
  const validBudget =
    hoursPerWeek !== null && Number.isFinite(hoursPerWeek) && hoursPerWeek >= 1
      ? hoursPerWeek
      : null;

  const roadmap = orderedRoadmap.map((item, idx) => {
    const order = idx + 1;
    let scheduledWeek: number | null = null;
    if (validBudget !== null && item.estimatedHours > 0) {
      scheduledWeek = Math.floor(cumulativeHours / validBudget) + 1;
      cumulativeHours += item.estimatedHours;
      maxWeek = Math.max(maxWeek, scheduledWeek);
    }
    return {
      ...item,
      roadmapOrder: order,
      scheduledWeek,
    };
  });

  const roadmapById = new Map(roadmap.map((item) => [item.skill.id, item]));
  const enrichedGapsByPriority = gapsByPriority.map((item) => {
    const scheduled = roadmapById.get(item.skill.id);
    return scheduled ?? item;
  });

  const readinessScore =
    totalRequired > 0 ? roundTo((totalAchieved / totalRequired) * 100, 1) : 100;
  const totalEstimatedHours = roundTo(
    roadmap.reduce((acc, item) => acc + item.estimatedHours, 0),
    1
  );

  return {
    role,
    scoringMethod,
    hoursPerWeek: validBudget,
    readinessScore,
    criticalGapCount: rawItems.filter((i) => i.severity === 'critical').length,
    moderateGapCount: rawItems.filter((i) => i.severity === 'moderate').length,
    satisfiedCount: rawItems.filter((i) => i.severity === 'satisfied').length,
    totalEstimatedHours,
    totalScheduledWeeks:
      validBudget !== null && totalEstimatedHours > 0
        ? Math.max(maxWeek, Math.ceil(totalEstimatedHours / validBudget))
        : 0,
    gapsByPriority: enrichedGapsByPriority,
    roadmap,
  };
}

export function exportRoadmapMarkdown(result: AnalysisResult): string {
  const lines: string[] = [
    `# CareerLens Study Roadmap — ${result.role.title} (v${result.role.version})`,
    '',
    `- **Readiness:** ${result.readinessScore.toFixed(1)}%`,
    `- **Scoring method:** \`${result.scoringMethod}\``,
    `- **Total estimated effort:** ${result.totalEstimatedHours.toFixed(1)} hrs`,
  ];

  if (result.hoursPerWeek !== null) {
    lines.push(
      `- **Weekly budget:** ${result.hoursPerWeek} hrs/week (~${result.totalScheduledWeeks} weeks)`
    );
  }

  lines.push('');

  if (result.roadmap.length === 0) {
    lines.push('All benchmark competencies for this role are currently satisfied.');
    return lines.join('\n');
  }

  let currentWeekHeader: number | null = null;

  for (const item of result.roadmap) {
    if (item.scheduledWeek !== null && item.scheduledWeek !== currentWeekHeader) {
      currentWeekHeader = item.scheduledWeek;
      lines.push(`## Week ${currentWeekHeader}`);
      lines.push('');
    }

    const levelLabel = item.isUnknown ? 'Unknown (0)' : `${item.currentLevel}/5`;
    lines.push(
      `- [ ] **${item.roadmapOrder}. ${item.skill.name}** — Current: ${levelLabel} -> Target: ${item.skill.requiredLevel}/5 | Gap: ${item.gapValue} | Priority: ${item.priorityScore.toFixed(2)} | Est: ${item.estimatedHours.toFixed(1)}h`
    );
    lines.push(`  - Rationale: ${item.rationale}`);
    if (item.skill.prerequisiteIds.length > 0) {
      const prereqNames = item.skill.prerequisiteIds
        .map((id) => result.role.skills.find((s) => s.id === id)?.name ?? id)
        .join(', ');
      lines.push(`  - Prerequisites: ${prereqNames}`);
    }
    for (const res of item.skill.resources) {
      lines.push(`  - Resource: [${res.title}](${res.url}) (${res.estimatedHours}h)`);
    }
    lines.push('');
  }

  return lines.join('\n').trimEnd() + '\n';
}
