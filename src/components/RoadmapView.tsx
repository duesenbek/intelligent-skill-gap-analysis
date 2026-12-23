import { useState } from 'react';
import {
  exportRoadmapMarkdown,
  type AnalysisResult,
  type ComputedGapItem,
} from '../domain/analysisEngine';
import { STUDIO_ASSETS } from '../domain/assetCatalog';
import {
  ArrowLeftIcon,
  CheckIcon,
  CopyIcon,
  DownloadIcon,
  ExternalLinkIcon,
} from './Icons';

interface RoadmapViewProps {
  analysis: AnalysisResult;
  onBack: () => void;
  onDownloadMarkdown: () => void;
}

export function RoadmapView({
  analysis,
  onBack,
  onDownloadMarkdown,
}: RoadmapViewProps) {
  const [copied, setCopied] = useState(false);

  const roadmapHero = STUDIO_ASSETS.find((a) => a.id === 'roadmap-tracks')!;

  const handleCopyMarkdown = async () => {
    const markdown = exportRoadmapMarkdown(analysis);
    try {
      await navigator.clipboard.writeText(markdown);
      setCopied(true);
      window.setTimeout(() => setCopied(false), 2000);
    } catch {
      setCopied(false);
    }
  };

  // Group milestones by scheduledWeek when weekly scheduling is active
  const groupedByWeek = new Map<number, ComputedGapItem[]>();
  for (const item of analysis.roadmap) {
    const wk = item.scheduledWeek ?? 1;
    const list = groupedByWeek.get(wk) ?? [];
    list.push(item);
    groupedByWeek.set(wk, list);
  }
  const weekGroups = Array.from(groupedByWeek.entries()).sort(([a], [b]) => a - b);

  return (
    <div className="space-y-8">
      <section className="overflow-hidden rounded-lg border border-[#E4E7EC] bg-white grid grid-cols-1 lg:grid-cols-12 items-stretch">
        <div className="lg:col-span-7 p-6 sm:p-8 flex flex-col justify-between">
          <div>
            <h1 className="font-display text-2xl sm:text-3xl font-bold tracking-[-0.025em] text-[#0F172A]">
              Sequenced study roadmap
            </h1>
            <p className="mt-2 text-[15px] leading-relaxed text-[#475569]">
              Topologically ordered for {analysis.role.title} so foundational prerequisites are
              completed before dependent architectural skills.
            </p>
          </div>

          <div className="mt-6 flex flex-wrap items-center gap-x-6 gap-y-2 border-t border-[#E4E7EC] pt-4 text-xs font-mono text-[#475569] tabular-nums">
            <span>{analysis.roadmap.length} milestones</span>
            <span>{analysis.totalEstimatedHours.toFixed(0)}h total effort</span>
            <span>
              {analysis.totalScheduledWeeks} weeks at {analysis.hoursPerWeek ?? 10}h/wk
            </span>
          </div>
        </div>

        <div className="lg:col-span-5 relative min-h-[180px] border-t lg:border-t-0 lg:border-l border-[#E4E7EC] bg-[#F1F3F6]">
          <img
            src={roadmapHero.src}
            alt={roadmapHero.name}
            referrerPolicy="no-referrer"
            className="h-full w-full object-cover"
          />
        </div>
      </section>

      {analysis.roadmap.length === 0 ? (
        <section className="rounded-lg border border-[#E4E7EC] bg-white px-6 py-12 text-center">
          <h2 className="font-display text-lg font-semibold text-[#0F172A]">
            All benchmark competencies satisfied
          </h2>
          <p className="mt-2 text-sm text-[#475569]">
            Your declared profile meets or exceeds every required threshold for{' '}
            {analysis.role.title}.
          </p>
        </section>
      ) : (
        <div className="space-y-8">
          {weekGroups.map(([weekNum, items]) => {
            const weekHours = items.reduce((sum, i) => sum + i.estimatedHours, 0);
            return (
              <section key={weekNum} className="space-y-3">
                <div className="flex items-baseline justify-between border-b border-[#E4E7EC] pb-2">
                  <h2 className="font-display text-base font-bold text-[#0F172A]">
                    Week {weekNum}
                  </h2>
                  <span className="font-mono text-xs text-[#64748B] tabular-nums">
                    {items.length} {items.length === 1 ? 'milestone' : 'milestones'} ·{' '}
                    {weekHours.toFixed(0)}h estimated
                  </span>
                </div>

                <ol className="space-y-4">
                  {items.map((item) => {
                    const prereqNames = item.skill.prerequisiteIds
                      .map((id) => analysis.role.skills.find((s) => s.id === id)?.name)
                      .filter(Boolean);

                    return (
                      <li
                        key={item.skill.id}
                        className="rounded-lg border border-[#E4E7EC] bg-white p-6"
                      >
                        <div className="flex flex-col gap-2 sm:flex-row sm:items-start sm:justify-between">
                          <div>
                            <div className="flex items-baseline gap-2.5">
                              <span className="font-mono text-xs font-semibold text-[#1D4ED8] tabular-nums">
                                {String(item.roadmapOrder).padStart(2, '0')}
                              </span>
                              <h3 className="font-display text-base font-bold text-[#0F172A]">
                                {item.skill.name}
                              </h3>
                            </div>
                            <p className="mt-1 text-xs text-[#64748B] font-mono tabular-nums">
                              Current: {item.isUnknown ? 'Unknown (0)' : `${item.currentLevel}/5`}{' '}
                              -&gt; Target: {item.skill.requiredLevel}/5 · Gap: {item.gapValue} ·
                              Priority: {item.priorityScore.toFixed(2)}
                            </p>
                          </div>

                          <span className="font-mono text-xs font-semibold text-[#0F172A] tabular-nums whitespace-nowrap">
                            {item.estimatedHours.toFixed(0)}h study
                          </span>
                        </div>

                        <div className="mt-4 rounded-md border border-[#E4E7EC] bg-[#F8F9FB] px-4 py-3 text-xs leading-relaxed text-[#334155]">
                          <p>{item.rationale}</p>
                          {prereqNames.length > 0 && (
                            <p className="mt-1.5 text-[#475569]">
                              <strong className="font-medium text-[#0F172A]">
                                Prerequisites:
                              </strong>{' '}
                              {prereqNames.join(', ')}
                            </p>
                          )}
                        </div>

                        {item.skill.resources.length > 0 && (
                          <div className="mt-4 flex flex-wrap items-center gap-x-5 gap-y-2 text-xs">
                            <span className="font-medium text-[#64748B]">Reference:</span>
                            {item.skill.resources.map((res) => (
                              <a
                                key={res.url}
                                href={res.url}
                                target="_blank"
                                rel="noreferrer"
                                className="inline-flex items-center gap-1 font-medium text-[#1D4ED8] hover:underline"
                              >
                                <span>{res.title}</span>
                                <ExternalLinkIcon width={13} height={13} />
                              </a>
                            ))}
                          </div>
                        )}
                      </li>
                    );
                  })}
                </ol>
              </section>
            );
          })}
        </div>
      )}

      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between border-t border-[#E4E7EC] pt-6">
        <button
          type="button"
          onClick={onBack}
          className="inline-flex h-10 items-center justify-center gap-2 rounded-md border border-[#CBD5E1] bg-white px-4 text-sm font-medium text-[#0F172A] hover:bg-[#F1F3F6] transition-colors whitespace-nowrap cursor-pointer"
        >
          <ArrowLeftIcon width={16} height={16} />
          <span>Back to Gap Audit</span>
        </button>

        <div className="flex items-center gap-3">
          <button
            type="button"
            onClick={handleCopyMarkdown}
            className="inline-flex h-10 items-center gap-2 rounded-md border border-[#CBD5E1] bg-white px-4 text-sm font-medium text-[#0F172A] hover:bg-[#F1F3F6] transition-colors whitespace-nowrap cursor-pointer"
          >
            {copied ? <CheckIcon width={16} height={16} /> : <CopyIcon width={16} height={16} />}
            <span>{copied ? 'Copied Markdown' : 'Copy Markdown'}</span>
          </button>

          <button
            type="button"
            onClick={onDownloadMarkdown}
            className="inline-flex h-10 items-center gap-2 rounded-md bg-[#1D4ED8] px-5 text-sm font-medium text-white hover:bg-[#1E40AF] transition-colors whitespace-nowrap cursor-pointer"
          >
            <DownloadIcon width={16} height={16} />
            <span>Download .md Checklist</span>
          </button>
        </div>
      </div>
    </div>
  );
}
