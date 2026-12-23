import type { AnalysisResult } from '../domain/analysisEngine';
import type { ScoringMethod } from '../domain/roles';
import { ArrowLeftIcon, ArrowRightIcon } from './Icons';

interface GapAuditViewProps {
  analysis: AnalysisResult;
  onChangeScoringMethod: (method: ScoringMethod) => void;
  onBack: () => void;
  onContinue: () => void;
}

const SCORING_TABS: ReadonlyArray<{ id: ScoringMethod; label: string }> = [
  { id: 'weighted_gap_v1', label: 'Weighted' },
  { id: 'unweighted_gap_v1', label: 'Unweighted' },
  { id: 'evidence_adjusted_v1', label: 'Evidence-adjusted' },
];

export function GapAuditView({
  analysis,
  onChangeScoringMethod,
  onBack,
  onContinue,
}: GapAuditViewProps) {
  return (
    <div className="space-y-8">
      <section className="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between border-b border-[#E4E7EC] pb-6">
        <div className="max-w-2xl">
          <h1 className="font-display text-2xl sm:text-3xl font-bold tracking-[-0.025em] text-[#0F172A]">
            Skill gap audit
          </h1>
          <p className="mt-2 text-[15px] leading-relaxed text-[#475569]">
            Deterministic delta for {analysis.role.title} using{' '}
            <code className="font-mono text-[13px] text-[#0F172A]">
              gap = max(0, required - effective_current)
            </code>
            . Switch formulas below to inspect priority sensitivity without altering your ratings.
          </p>
        </div>

        <div
          role="group"
          aria-label="Scoring method simulation"
          className="inline-flex items-center rounded-md border border-[#CBD5E1] bg-[#F1F3F6] p-1 shrink-0 self-start lg:self-auto"
        >
          {SCORING_TABS.map((tab) => {
            const active = analysis.scoringMethod === tab.id;
            return (
              <button
                key={tab.id}
                type="button"
                onClick={() => onChangeScoringMethod(tab.id)}
                aria-pressed={active}
                className={`h-8 rounded px-3 text-xs font-medium transition-colors whitespace-nowrap cursor-pointer ${
                  active
                    ? 'bg-white text-[#0F172A] shadow-xs'
                    : 'text-[#475569] hover:text-[#0F172A]'
                }`}
              >
                {tab.label}
              </button>
            );
          })}
        </div>
      </section>

      <section
        aria-label="Key readiness metrics"
        className="grid grid-cols-2 lg:grid-cols-4 divide-y lg:divide-y-0 lg:divide-x divide-[#E4E7EC] rounded-lg border border-[#E4E7EC] bg-white"
      >
        <div className="p-5">
          <p className="text-xs font-medium text-[#64748B]">Benchmark readiness</p>
          <p
            data-testid="metric-readiness"
            className="mt-2 font-mono text-2xl sm:text-3xl font-semibold text-[#0F172A] tabular-nums"
          >
            {analysis.readinessScore.toFixed(1)}%
          </p>
          <p className="mt-1 text-xs text-[#64748B] font-mono tabular-nums">
            {analysis.satisfiedCount} of {analysis.role.skills.length} met
          </p>
        </div>

        <div className="p-5">
          <p className="text-xs font-medium text-[#64748B]">Critical deficits</p>
          <p
            data-testid="metric-critical"
            className="mt-2 font-mono text-2xl sm:text-3xl font-semibold text-[#B91C1C] tabular-nums"
          >
            {analysis.criticalGapCount}
          </p>
          <p className="mt-1 text-xs text-[#64748B] font-mono tabular-nums">
            {analysis.moderateGapCount} moderate (-1)
          </p>
        </div>

        <div className="p-5">
          <p className="text-xs font-medium text-[#64748B]">Estimated study effort</p>
          <p
            data-testid="metric-hours"
            className="mt-2 font-mono text-2xl sm:text-3xl font-semibold text-[#0F172A] tabular-nums"
          >
            {analysis.totalEstimatedHours.toFixed(0)}h
          </p>
          <p className="mt-1 text-xs text-[#64748B]">Across pending milestones</p>
        </div>

        <div className="p-5">
          <p className="text-xs font-medium text-[#64748B]">Scheduled horizon</p>
          <p
            data-testid="metric-weeks"
            className="mt-2 font-mono text-2xl sm:text-3xl font-semibold text-[#1D4ED8] tabular-nums"
          >
            {analysis.totalScheduledWeeks} wks
          </p>
          <p className="mt-1 text-xs text-[#64748B] font-mono tabular-nums">
            At {analysis.hoursPerWeek ?? 10} hrs/week
          </p>
        </div>
      </section>

      <section aria-label="Prioritized competency breakdown" className="rounded-lg border border-[#E4E7EC] bg-white">
        <div className="flex items-center justify-between border-b border-[#E4E7EC] px-6 py-4">
          <h2 className="font-display text-base font-semibold text-[#0F172A]">
            Competency priority breakdown
          </h2>
          <div className="flex items-center gap-4 text-xs text-[#64748B]">
            <span className="inline-flex items-center gap-1.5">
              <span className="h-2.5 w-2.5 rounded-[2px] bg-[#1D4ED8]" aria-hidden="true" />
              Current
            </span>
            <span className="inline-flex items-center gap-1.5">
              <span className="h-2.5 w-2.5 rounded-[2px] bg-[#DC2626]/75" aria-hidden="true" />
              Deficit to target
            </span>
          </div>
        </div>

        <ul className="divide-y divide-[#E4E7EC]">
          {analysis.gapsByPriority.map((item) => {
            const currentPct = (item.effectiveCurrentLevel / 5) * 100;
            const gapPct = (item.gapValue / 5) * 100;

            const statusColor =
              item.severity === 'critical'
                ? 'text-[#B91C1C]'
                : item.severity === 'moderate'
                  ? 'text-[#B45309]'
                  : 'text-[#15803D]';

            const statusText =
              item.severity === 'critical'
                ? `Critical · -${item.gapValue}`
                : item.severity === 'moderate'
                  ? 'Moderate · -1'
                  : 'Satisfied';

            const gapBarColor =
              item.severity === 'critical' ? 'bg-[#DC2626]/80' : 'bg-[#D97706]/80';

            return (
              <li key={item.skill.id} className="px-6 py-5">
                <div className="flex flex-col gap-2 sm:flex-row sm:items-baseline sm:justify-between">
                  <div>
                    <span className="text-[15px] font-semibold text-[#0F172A]">
                      {item.skill.name}
                    </span>
                    <span className="ml-2 text-xs text-[#64748B]">
                      {item.skill.category}
                    </span>
                  </div>

                  <div className="flex items-center gap-4 text-xs font-mono tabular-nums whitespace-nowrap">
                    <span className={`font-semibold ${statusColor}`}>{statusText}</span>
                    <span className="text-[#475569]">
                      Priority {item.priorityScore.toFixed(2)}
                    </span>
                  </div>
                </div>

                <div
                  className="mt-3 flex h-2 w-full overflow-hidden rounded-[2px] bg-[#E4E7EC]"
                  role="img"
                  aria-label={`${item.skill.name}: current level ${item.effectiveCurrentLevel} of 5, target level ${item.skill.requiredLevel} of 5`}
                >
                  {currentPct > 0 && (
                    <div
                      className="h-full bg-[#1D4ED8]"
                      style={{ width: `${currentPct}%` }}
                    />
                  )}
                  {gapPct > 0 && (
                    <div
                      className={`h-full ${gapBarColor}`}
                      style={{ width: `${gapPct}%` }}
                    />
                  )}
                </div>

                <div className="mt-2.5 flex flex-wrap items-center justify-between gap-2 text-xs text-[#64748B]">
                  <span className="font-mono tabular-nums">
                    Current: {item.isUnknown ? 'Unknown (0)' : `${item.currentLevel}/5`} ·
                    Target: {item.skill.requiredLevel}/5 · Est: {item.estimatedHours.toFixed(0)}h
                  </span>
                  <span className="text-[#475569]">{item.rationale}</span>
                </div>
              </li>
            );
          })}
        </ul>
      </section>

      <div className="flex items-center justify-between border-t border-[#E4E7EC] pt-6">
        <button
          type="button"
          onClick={onBack}
          className="inline-flex h-10 items-center gap-2 rounded-md border border-[#CBD5E1] bg-white px-4 text-sm font-medium text-[#0F172A] hover:bg-[#F1F3F6] transition-colors whitespace-nowrap cursor-pointer"
        >
          <ArrowLeftIcon width={16} height={16} />
          <span>Adjust Ratings</span>
        </button>

        <button
          type="button"
          onClick={onContinue}
          className="inline-flex h-10 items-center gap-2 rounded-md bg-[#1D4ED8] px-5 text-sm font-medium text-white hover:bg-[#1E40AF] transition-colors whitespace-nowrap cursor-pointer"
        >
          <span>View Study Roadmap</span>
          <ArrowRightIcon width={16} height={16} />
        </button>
      </div>
    </div>
  );
}
