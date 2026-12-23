import { BrandMarkIcon, CloseIcon } from './Icons';

export type WorkspaceSection = 'roles' | 'skills' | 'audit' | 'roadmap' | 'assets';

interface SidebarProps {
  activeSection: WorkspaceSection;
  selectedRoleTitle: string;
  readinessScore: number;
  mobileOpen: boolean;
  onSelectSection: (section: WorkspaceSection) => void;
  onCloseMobile: () => void;
}

const WORKFLOW_ITEMS: ReadonlyArray<{
  id: WorkspaceSection;
  index: string;
  label: string;
}> = [
  { id: 'roles', index: '01', label: 'Target Role' },
  { id: 'skills', index: '02', label: 'Skill Matrix' },
  { id: 'audit', index: '03', label: 'Gap Audit' },
  { id: 'roadmap', index: '04', label: 'Study Roadmap' },
];

export function Sidebar({
  activeSection,
  selectedRoleTitle,
  readinessScore,
  mobileOpen,
  onSelectSection,
  onCloseMobile,
}: SidebarProps) {
  const handleNav = (section: WorkspaceSection) => {
    onSelectSection(section);
    onCloseMobile();
  };

  const navContent = (
    <div className="flex h-full flex-col justify-between bg-white border-r border-[#E4E7EC]">
      <div>
        <div className="flex h-16 items-center justify-between px-6 border-b border-[#E4E7EC]">
          <a
            href="#roles"
            onClick={(e) => {
              e.preventDefault();
              handleNav('roles');
            }}
            className="flex items-center gap-2.5 text-[#0F172A] whitespace-nowrap shrink-0"
          >
            <BrandMarkIcon />
            <span className="font-display text-[17px] font-bold tracking-[-0.02em]">
              CareerLens
            </span>
          </a>
          <button
            type="button"
            onClick={onCloseMobile}
            aria-label="Close navigation menu"
            className="lg:hidden inline-flex h-9 w-9 items-center justify-center rounded-md text-[#475569] hover:bg-[#F1F3F6]"
          >
            <CloseIcon />
          </button>
        </div>

        <nav aria-label="Assessment workflow" className="px-4 py-6">
          <p className="px-2.5 mb-2 text-xs font-medium text-[#64748B]">
            Assessment workflow
          </p>
          <ul className="space-y-1">
            {WORKFLOW_ITEMS.map((item) => {
              const isActive = activeSection === item.id;
              return (
                <li key={item.id}>
                  <button
                    type="button"
                    onClick={() => handleNav(item.id)}
                    aria-current={isActive ? 'page' : undefined}
                    className={`flex w-full items-center gap-3 rounded-md px-2.5 py-2.5 text-sm transition-colors duration-150 whitespace-nowrap ${
                      isActive
                        ? 'bg-[#EFF4FF] text-[#1D4ED8] font-semibold'
                        : 'text-[#334155] hover:bg-[#F1F3F6] hover:text-[#0F172A] font-medium'
                    }`}
                  >
                    <span
                      className={`font-mono text-xs tabular-nums ${
                        isActive ? 'text-[#1D4ED8]' : 'text-[#94A3B8]'
                      }`}
                    >
                      {item.index}
                    </span>
                    <span>{item.label}</span>
                  </button>
                </li>
              );
            })}
          </ul>

          <div className="my-6 border-t border-[#E4E7EC]" />

          <p className="px-2.5 mb-2 text-xs font-medium text-[#64748B]">
            Production assets
          </p>
          <button
            type="button"
            onClick={() => handleNav('assets')}
            aria-current={activeSection === 'assets' ? 'page' : undefined}
            className={`flex w-full items-center justify-between rounded-md px-2.5 py-2.5 text-sm transition-colors duration-150 whitespace-nowrap ${
              activeSection === 'assets'
                ? 'bg-[#EFF4FF] text-[#1D4ED8] font-semibold'
                : 'text-[#334155] hover:bg-[#F1F3F6] hover:text-[#0F172A] font-medium'
            }`}
          >
            <span>Brand &amp; Asset Kit</span>
            <span className="font-mono text-xs text-[#64748B] tabular-nums">SVG / JSON</span>
          </button>
        </nav>
      </div>

      <div className="border-t border-[#E4E7EC] px-6 py-5">
        <p className="text-xs text-[#64748B]">Active benchmark</p>
        <p className="mt-1 text-sm font-semibold text-[#0F172A] truncate">
          {selectedRoleTitle}
        </p>
        <div className="mt-3 flex items-baseline justify-between text-xs">
          <span className="text-[#64748B]">Current readiness</span>
          <span className="font-mono font-semibold text-[#0F172A] tabular-nums">
            {readinessScore.toFixed(1)}%
          </span>
        </div>
        <div className="mt-1.5 h-1.5 w-full overflow-hidden rounded-sm bg-[#E4E7EC]">
          <div
            className="h-full bg-[#1D4ED8] transition-all duration-200"
            style={{ width: `${Math.min(100, Math.max(0, readinessScore))}%` }}
          />
        </div>
      </div>
    </div>
  );

  return (
    <>
      <aside className="hidden lg:block lg:w-[248px] lg:shrink-0 lg:sticky lg:top-0 lg:h-screen">
        {navContent}
      </aside>

      {mobileOpen && (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <div
            className="fixed inset-0 bg-[#0F172A]/40"
            onClick={onCloseMobile}
            aria-hidden="true"
          />
          <div className="relative z-10 w-[264px] max-w-[85vw] h-full">{navContent}</div>
        </div>
      )}
    </>
  );
}
