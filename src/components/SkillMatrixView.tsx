import {
  PROFICIENCY_RUBRIC,
  type EvidenceType,
  type RoleProfile,
  type ScoringMethod,
  type SkillRatingInput,
} from '../domain/roles';
import { ArrowLeftIcon, ArrowRightIcon } from './Icons';

interface SkillMatrixViewProps {
  role: RoleProfile;
  ratings: Record<string, SkillRatingInput>;
  scoringMethod: ScoringMethod;
  hoursPerWeek: number;
  onUpdateRating: (skillId: string, next: SkillRatingInput) => void;
  onApplyPreset: (preset: 'student' | 'graduate') => void;
  onChangeScoringMethod: (method: ScoringMethod) => void;
  onChangeHoursPerWeek: (hours: number) => void;
  onBack: () => void;
  onContinue: () => void;
}

const LEVELS: ReadonlyArray<1 | 2 | 3 | 4 | 5> = [1, 2, 3, 4, 5];

export function SkillMatrixView({
  role,
  ratings,
  scoringMethod,
  hoursPerWeek,
  onUpdateRating,
  onApplyPreset,
  onChangeScoringMethod,
  onChangeHoursPerWeek,
  onBack,
  onContinue,
}: SkillMatrixViewProps) {
  const handleSelectLevel = (skillId: string, level: 1 | 2 | 3 | 4 | 5 | null) => {
    const existing = ratings[skillId];
    onUpdateRating(skillId, {
      skillId,
      currentLevel: level,
      isUnknown: level === null,
      evidenceType: level === null ? 'self_reported' : (existing?.evidenceType ?? 'self_reported'),
      evidenceUrl: existing?.evidenceUrl,
    });
  };

  const handleSelectEvidence = (skillId: string, evidenceType: EvidenceType) => {
    const existing = ratings[skillId];
    if (!existing) return;
    onUpdateRating(skillId, {
      ...existing,
      evidenceType,
    });
  };

  return (
    <div className="space-y-8">
      <section className="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between border-b border-[#E4E7EC] pb-6">
        <div className="max-w-2xl">
          <h1 className="font-display text-2xl sm:text-3xl font-bold tracking-[-0.025em] text-[#0F172A]">
            Rate current proficiency
          </h1>
          <p className="mt-2 text-[15px] leading-relaxed text-[#475569]">
            Assess each competency required for {role.title}. Selecting{' '}
            <span className="font-medium text-[#0F172A]">Unknown</span> records an unassessed
            skill separately from Novice level 1.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2 shrink-0">
          <span className="text-xs text-[#64748B] mr-1">Load preset:</span>
          <button
            type="button"
            onClick={() => onApplyPreset('student')}
            className="h-10 rounded-md border border-[#CBD5E1] bg-white px-3.5 text-xs font-medium text-[#0F172A] hover:bg-[#F1F3F6] transition-colors whitespace-nowrap cursor-pointer"
          >
            3rd-Year Student
          </button>
          <button
            type="button"
            onClick={() => onApplyPreset('graduate')}
            className="h-10 rounded-md border border-[#CBD5E1] bg-white px-3.5 text-xs font-medium text-[#0F172A] hover:bg-[#F1F3F6] transition-colors whitespace-nowrap cursor-pointer"
          >
            Prepared Graduate
          </button>
        </div>
      </section>

      <section className="grid grid-cols-1 gap-4 md:grid-cols-2 rounded-lg border border-[#E4E7EC] bg-white p-5">
        <div>
          <label
            htmlFor="scoring-method-select"
            className="block text-xs font-medium text-[#475569]"
          >
            Priority scoring formula
          </label>
          <select
            id="scoring-method-select"
            value={scoringMethod}
            onChange={(e) => onChangeScoringMethod(e.target.value as ScoringMethod)}
            className="mt-1.5 h-10 w-full rounded-md border border-[#CBD5E1] bg-white px-3 text-sm text-[#0F172A]"
          >
            <option value="weighted_gap_v1">Weighted gap (gap × market weight)</option>
            <option value="unweighted_gap_v1">Unweighted gap (raw level delta)</option>
            <option value="evidence_adjusted_v1">
              Evidence-adjusted (prioritizes unverified claims)
            </option>
          </select>
        </div>

        <div>
          <label
            htmlFor="hours-per-week-input"
            className="block text-xs font-medium text-[#475569]"
          >
            Weekly study budget (hours / week)
          </label>
          <div className="mt-1.5 flex items-center gap-3">
            <input
              id="hours-per-week-input"
              type="number"
              min={1}
              max={60}
              step={1}
              value={hoursPerWeek}
              onChange={(e) => {
                const parsed = Number(e.target.value);
                if (Number.isFinite(parsed)) {
                  onChangeHoursPerWeek(Math.min(60, Math.max(1, Math.round(parsed))));
                }
              }}
              className="h-10 w-28 rounded-md border border-[#CBD5E1] bg-white px-3 font-mono text-sm text-[#0F172A] tabular-nums"
            />
            <span className="text-xs text-[#64748B]">
              Used to schedule milestones into target weeks
            </span>
          </div>
        </div>
      </section>

      <section aria-label="Proficiency scale reference" className="text-xs text-[#64748B]">
        <div className="flex flex-wrap gap-x-4 gap-y-1">
          {PROFICIENCY_RUBRIC.map((item) => (
            <span key={item.level}>
              <strong className="font-mono font-semibold text-[#0F172A] tabular-nums">
                {item.level}
              </strong>{' '}
              {item.label}
            </span>
          ))}
        </div>
      </section>

      <div className="overflow-x-auto rounded-lg border border-[#E4E7EC] bg-white">
        <table className="w-full min-w-[760px] border-collapse text-left">
          <thead>
            <tr className="border-b border-[#E4E7EC] bg-[#F8F9FB] text-xs font-medium text-[#475569]">
              <th scope="col" className="py-3.5 pl-5 pr-4">
                Competency
              </th>
              <th scope="col" className="py-3.5 px-4 text-right whitespace-nowrap">
                Benchmark
              </th>
              <th scope="col" className="py-3.5 px-4 text-right whitespace-nowrap">
                Market Weight
              </th>
              <th scope="col" className="py-3.5 px-4 whitespace-nowrap">
                Declared Level
              </th>
              <th scope="col" className="py-3.5 pl-4 pr-5 whitespace-nowrap">
                Verification
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-[#E4E7EC] text-sm">
            {role.skills.map((skill) => {
              const rating = ratings[skill.id];
              const isUnknown = rating ? rating.isUnknown || rating.currentLevel === null : true;
              const currentLevel = isUnknown ? null : rating.currentLevel;

              return (
                <tr
                  key={skill.id}
                  className="hover:bg-[#F8F9FB]/70 transition-colors duration-100"
                >
                  <td className="py-3.5 pl-5 pr-4 align-middle">
                    <div className="font-medium text-[#0F172A]">{skill.name}</div>
                    <div className="mt-0.5 text-xs text-[#64748B]">
                      <span>{skill.category}</span>
                      <span className="mx-1.5" aria-hidden="true">
                        ·
                      </span>
                      <span className="font-mono tabular-nums">
                        {skill.vacancyHitCount}/{skill.vacancySampleSize} vacancies
                      </span>
                      <span className="mx-1.5" aria-hidden="true">
                        ·
                      </span>
                      <span className="font-mono tabular-nums">
                        {skill.estimatedHoursPerLevel}h/lvl
                      </span>
                    </div>
                  </td>

                  <td className="py-3.5 px-4 text-right align-middle font-mono text-sm font-medium text-[#0F172A] tabular-nums whitespace-nowrap">
                    {skill.requiredLevel} / 5
                  </td>

                  <td className="py-3.5 px-4 text-right align-middle font-mono text-sm text-[#475569] tabular-nums whitespace-nowrap">
                    {skill.importanceWeight.toFixed(2)}
                  </td>

                  <td className="py-3.5 px-4 align-middle">
                    <div
                      role="group"
                      aria-label={`Proficiency level for ${skill.name}`}
                      className="inline-flex items-center rounded-md border border-[#CBD5E1] bg-[#F8F9FB] p-0.5"
                    >
                      <button
                        type="button"
                        onClick={() => handleSelectLevel(skill.id, null)}
                        aria-pressed={isUnknown}
                        className={`h-8 rounded px-2.5 text-xs font-medium transition-colors whitespace-nowrap cursor-pointer ${
                          isUnknown
                            ? 'bg-[#0F172A] text-white'
                            : 'text-[#475569] hover:text-[#0F172A]'
                        }`}
                      >
                        Unknown
                      </button>
                      {LEVELS.map((num) => {
                        const active = !isUnknown && currentLevel === num;
                        return (
                          <button
                            key={num}
                            type="button"
                            onClick={() => handleSelectLevel(skill.id, num)}
                            aria-pressed={active}
                            aria-label={`${skill.name} level ${num}`}
                            className={`h-8 w-8 rounded font-mono text-xs font-semibold tabular-nums transition-colors cursor-pointer ${
                              active
                                ? 'bg-[#1D4ED8] text-white'
                                : 'text-[#475569] hover:text-[#0F172A]'
                            }`}
                          >
                            {num}
                          </button>
                        );
                      })}
                    </div>
                  </td>

                  <td className="py-3.5 pl-4 pr-5 align-middle">
                    <label htmlFor={`evidence-${skill.id}`} className="sr-only">
                      Evidence type for {skill.name}
                    </label>
                    <select
                      id={`evidence-${skill.id}`}
                      disabled={isUnknown}
                      value={rating?.evidenceType ?? 'self_reported'}
                      onChange={(e) =>
                        handleSelectEvidence(skill.id, e.target.value as EvidenceType)
                      }
                      className="h-9 rounded-md border border-[#CBD5E1] bg-white px-2.5 text-xs text-[#334155] disabled:bg-[#F1F3F6] disabled:text-[#94A3B8]"
                    >
                      <option value="self_reported">Self-reported</option>
                      <option value="evidence_linked">Evidence linked</option>
                      <option value="quiz_checked">Quiz checked</option>
                    </select>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>

      <div className="flex items-center justify-between border-t border-[#E4E7EC] pt-6">
        <button
          type="button"
          onClick={onBack}
          className="inline-flex h-10 items-center gap-2 rounded-md border border-[#CBD5E1] bg-white px-4 text-sm font-medium text-[#0F172A] hover:bg-[#F1F3F6] transition-colors whitespace-nowrap cursor-pointer"
        >
          <ArrowLeftIcon width={16} height={16} />
          <span>Back to Target Role</span>
        </button>

        <button
          type="button"
          onClick={onContinue}
          className="inline-flex h-10 items-center gap-2 rounded-md bg-[#1D4ED8] px-5 text-sm font-medium text-white hover:bg-[#1E40AF] transition-colors whitespace-nowrap cursor-pointer"
        >
          <span>Run Gap Audit</span>
          <ArrowRightIcon width={16} height={16} />
        </button>
      </div>
    </div>
  );
}
