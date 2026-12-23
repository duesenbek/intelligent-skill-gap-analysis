import { ArrowRightIcon, DownloadIcon, MenuIcon } from './Icons';
import type { WorkspaceSection } from './Sidebar';

interface TopBarProps {
  activeSection: WorkspaceSection;
  roleTitle: string;
  onOpenMobileMenu: () => void;
  onPrimaryAction: () => void;
}

const SECTION_LABELS: Record<WorkspaceSection, string> = {
  roles: 'Target Role',
  skills: 'Skill Matrix',
  audit: 'Gap Audit',
  roadmap: 'Study Roadmap',
  assets: 'Brand & Asset Kit',
};

const ACTION_CONFIG: Record<
  WorkspaceSection,
  { label: string; icon: 'arrow' | 'download' }
> = {
  roles: { label: 'Rate Current Skills', icon: 'arrow' },
  skills: { label: 'View Gap Audit', icon: 'arrow' },
  audit: { label: 'Open Study Roadmap', icon: 'arrow' },
  roadmap: { label: 'Download Markdown', icon: 'download' },
  assets: { label: 'Download Tokens JSON', icon: 'download' },
};

export function TopBar({
  activeSection,
  roleTitle,
  onOpenMobileMenu,
  onPrimaryAction,
}: TopBarProps) {
  const action = ACTION_CONFIG[activeSection];

  return (
    <header className="sticky top-0 z-30 flex h-16 items-center justify-between gap-6 border-b border-[#E4E7EC] bg-white px-4 sm:px-8">
      <div className="flex items-center gap-3 min-w-0">
        <button
          type="button"
          onClick={onOpenMobileMenu}
          aria-label="Open navigation menu"
          className="lg:hidden inline-flex h-10 w-10 shrink-0 items-center justify-center rounded-md border border-[#E4E7EC] text-[#0F172A] hover:bg-[#F1F3F6]"
        >
          <MenuIcon />
        </button>

        <nav aria-label="Breadcrumb" className="flex items-center gap-2 text-sm min-w-0">
          <span className="text-[#64748B] whitespace-nowrap hidden sm:inline">
            {roleTitle}
          </span>
          <span className="text-[#CBD5E1] hidden sm:inline" aria-hidden="true">
            /
          </span>
          <span className="font-medium text-[#0F172A] truncate">
            {SECTION_LABELS[activeSection]}
          </span>
        </nav>
      </div>

      <div className="flex items-center shrink-0">
        <button
          type="button"
          onClick={onPrimaryAction}
          className="inline-flex h-10 items-center gap-2 rounded-md bg-[#1D4ED8] px-4 text-sm font-medium text-white transition-colors duration-150 hover:bg-[#1E40AF] whitespace-nowrap shrink-0 cursor-pointer"
        >
          <span>{action.label}</span>
          {action.icon === 'arrow' ? (
            <ArrowRightIcon width={16} height={16} />
          ) : (
            <DownloadIcon width={16} height={16} />
          )}
        </button>
      </div>
    </header>
  );
}
