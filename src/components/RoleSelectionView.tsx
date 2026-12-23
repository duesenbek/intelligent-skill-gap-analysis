import { useState } from 'react';
import type { RoleProfile, RoleSlug } from '../domain/roles';
import { STUDIO_ASSETS } from '../domain/assetCatalog';
import { ArrowRightIcon, CheckIcon, SearchIcon } from './Icons';

interface RoleSelectionViewProps {
  roles: ReadonlyArray<RoleProfile>;
  selectedSlug: RoleSlug;
  onSelectRole: (slug: RoleSlug) => void;
  onContinue: () => void;
}

export function RoleSelectionView({
  roles,
  selectedSlug,
  onSelectRole,
  onContinue,
}: RoleSelectionViewProps) {
  const [query, setQuery] = useState('');

  const trimmed = query.trim().toLowerCase();
  const filteredRoles = roles.filter((role) => {
    if (!trimmed) return true;
    const inTitle = role.title.toLowerCase().includes(trimmed);
    const inSummary = role.summary.toLowerCase().includes(trimmed);
    const inSkill = role.skills.some((s) => s.name.toLowerCase().includes(trimmed));
    return inTitle || inSummary || inSkill;
  });

  const blocksArt = STUDIO_ASSETS.find((a) => a.id === 'skill-blocks')!;
  const dialArt = STUDIO_ASSETS.find((a) => a.id === 'calibration-dial')!;

  return (
    <div className="space-y-8">
      <section className="flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between border-b border-[#E4E7EC] pb-6">
        <div className="max-w-2xl">
          <h1 className="font-display text-2xl sm:text-3xl font-bold tracking-[-0.025em] text-[#0F172A]">
            Select a target engineering role
          </h1>
          <p className="mt-2 text-[15px] leading-relaxed text-[#475569]">
            Benchmark your current competencies against versioned role requirements backed by
            sampled job-market provenance and explicit prerequisite graphs.
          </p>
        </div>

        <div className="relative w-full sm:w-72 shrink-0">
          <label htmlFor="role-search" className="sr-only">
            Filter roles or skills
          </label>
          <span className="pointer-events-none absolute inset-y-0 left-3 flex items-center text-[#64748B]">
            <SearchIcon width={16} height={16} />
          </span>
          <input
            id="role-search"
            type="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Filter roles or skills..."
            className="h-10 w-full rounded-md border border-[#CBD5E1] bg-white pl-9 pr-3 text-sm text-[#0F172A] placeholder:text-[#94A3B8]"
          />
        </div>
      </section>

      {filteredRoles.length === 0 ? (
        <div className="rounded-lg border border-[#E4E7EC] bg-white px-6 py-12 text-center">
          <p className="text-base font-semibold text-[#0F172A]">No matching role benchmarks</p>
          <p className="mt-1 text-sm text-[#64748B]">
            Clear your search query to inspect available software engineering benchmarks.
          </p>
          <button
            type="button"
            onClick={() => setQuery('')}
            className="mt-4 inline-flex h-10 items-center rounded-md border border-[#CBD5E1] bg-white px-4 text-sm font-medium text-[#0F172A] hover:bg-[#F1F3F6] cursor-pointer"
          >
            Reset search
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2 items-stretch">
          {filteredRoles.map((role) => {
            const isSelected = role.slug === selectedSlug;
            const visual =
              role.slug === 'junior-flutter-developer' ? blocksArt : dialArt;
            const totalBaseHours = role.skills.reduce(
              (acc, s) => acc + s.estimatedHoursPerLevel,
              0
            );

            return (
              <article
                key={role.id}
                className={`flex flex-col justify-between overflow-hidden rounded-lg border bg-white transition-colors duration-150 ${
                  isSelected
                    ? 'border-[#1D4ED8] ring-1 ring-[#1D4ED8]'
                    : 'border-[#E4E7EC] hover:border-[#CBD5E1]'
                }`}
              >
                <div>
                  <div className="relative h-44 w-full overflow-hidden border-b border-[#E4E7EC] bg-[#F1F3F6]">
                    <img
                      src={visual.src}
                      alt={visual.name}
                      referrerPolicy="no-referrer"
                      className="h-full w-full object-cover"
                    />
                  </div>

                  <div className="p-6">
                    <div className="flex items-start justify-between gap-4">
                      <div>
                        <h2 className="font-display text-lg font-bold tracking-[-0.015em] text-[#0F172A]">
                          {role.title}
                        </h2>
                        <div className="mt-1 flex flex-wrap items-center gap-x-2 gap-y-1 text-xs text-[#64748B]">
                          <span>{role.seniority}</span>
                          <span aria-hidden="true">·</span>
                          <span className="font-mono tabular-nums">
                            {role.skills.length} competencies
                          </span>
                          <span aria-hidden="true">·</span>
                          <span className="font-mono tabular-nums">
                            {role.vacancySampleSize} vacancies sampled
                          </span>
                          <span aria-hidden="true">·</span>
                          <span className="font-mono tabular-nums">v{role.version}</span>
                        </div>
                      </div>

                      {isSelected && (
                        <span className="inline-flex items-center gap-1 text-xs font-semibold text-[#1D4ED8] whitespace-nowrap shrink-0">
                          <CheckIcon width={14} height={14} />
                          Selected
                        </span>
                      )}
                    </div>

                    <p className="mt-4 text-sm leading-relaxed text-[#475569]">
                      {role.summary}
                    </p>

                    <div className="mt-5 border-t border-[#E4E7EC] pt-4">
                      <p className="text-xs font-medium text-[#64748B]">Core competencies</p>
                      <p className="mt-1.5 text-xs leading-relaxed text-[#334155]">
                        {role.skills.map((s) => s.name).join(' · ')}
                      </p>
                    </div>
                  </div>
                </div>

                <div className="flex items-center justify-between border-t border-[#E4E7EC] bg-[#F8F9FB] px-6 py-4">
                  <span className="font-mono text-xs text-[#64748B] tabular-nums">
                    ~{totalBaseHours}h / level sum
                  </span>

                  <button
                    type="button"
                    onClick={() => onSelectRole(role.slug)}
                    className={`inline-flex h-10 items-center gap-2 rounded-md px-4 text-sm font-medium transition-colors duration-150 whitespace-nowrap cursor-pointer ${
                      isSelected
                        ? 'bg-[#0F172A] text-white hover:bg-[#1E293B]'
                        : 'border border-[#CBD5E1] bg-white text-[#0F172A] hover:bg-[#F1F3F6]'
                    }`}
                  >
                    {isSelected ? 'Active benchmark' : `Select ${role.title}`}
                  </button>
                </div>
              </article>
            );
          })}
        </div>
      )}

      <div className="flex items-center justify-between border-t border-[#E4E7EC] pt-6">
        <p className="text-sm text-[#64748B]">
          Benchmark profiles are immutable once published for reproducible comparisons.
        </p>
        <button
          type="button"
          onClick={onContinue}
          className="inline-flex h-10 items-center gap-2 rounded-md bg-[#1D4ED8] px-5 text-sm font-medium text-white hover:bg-[#1E40AF] transition-colors duration-150 whitespace-nowrap shrink-0 cursor-pointer"
        >
          <span>Continue to Skill Matrix</span>
          <ArrowRightIcon width={16} height={16} />
        </button>
      </div>
    </div>
  );
}
