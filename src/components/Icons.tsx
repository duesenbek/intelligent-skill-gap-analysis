import type { SVGProps } from 'react';

type IconProps = SVGProps<SVGSVGElement>;

const baseProps: IconProps = {
  width: 18,
  height: 18,
  viewBox: '0 0 20 20',
  fill: 'none',
  stroke: 'currentColor',
  strokeWidth: 1.5,
  strokeLinecap: 'round',
  strokeLinejoin: 'round',
  'aria-hidden': true,
};

export function BrandMarkIcon(props: IconProps) {
  return (
    <svg viewBox="0 0 64 64" width={28} height={28} fill="none" aria-hidden="true" {...props}>
      <rect width="64" height="64" rx="15" fill="#0F172A" />
      <circle cx="32" cy="32" r="22" stroke="#F8FAFC" strokeWidth="2.6" />
      <line x1="32" y1="6.5" x2="32" y2="13.5" stroke="#F8FAFC" strokeWidth="2.6" />
      <line x1="32" y1="50.5" x2="32" y2="57.5" stroke="#F8FAFC" strokeWidth="2.6" />
      <line x1="6.5" y1="32" x2="13.5" y2="32" stroke="#F8FAFC" strokeWidth="2.6" />
      <line x1="50.5" y1="32" x2="57.5" y2="32" stroke="#F8FAFC" strokeWidth="2.6" />
      <polygon points="20,44 20,36 28,36 28,28 36,28 36,35 27,44" fill="#F8FAFC" />
      <polygon points="36,20 44,20 44,27 36,35" fill="#2563EB" />
    </svg>
  );
}

export function ArrowRightIcon(props: IconProps) {
  return (
    <svg {...baseProps} {...props}>
      <path d="M4.5 10h11" />
      <path d="M11 5.5L15.5 10 11 14.5" />
    </svg>
  );
}

export function ArrowLeftIcon(props: IconProps) {
  return (
    <svg {...baseProps} {...props}>
      <path d="M15.5 10h-11" />
      <path d="M9 5.5L4.5 10 9 14.5" />
    </svg>
  );
}

export function CheckIcon(props: IconProps) {
  return (
    <svg {...baseProps} {...props}>
      <path d="M4.5 10.5l3.5 3.5 7.5-8" />
    </svg>
  );
}

export function SearchIcon(props: IconProps) {
  return (
    <svg {...baseProps} {...props}>
      <circle cx="9" cy="9" r="5.5" />
      <path d="M13.5 13.5L17 17" />
    </svg>
  );
}

export function CopyIcon(props: IconProps) {
  return (
    <svg {...baseProps} {...props}>
      <rect x="7" y="7" width="9.5" height="9.5" rx="1.5" />
      <path d="M13 7V5a1.5 1.5 0 0 0-1.5-1.5H5A1.5 1.5 0 0 0 3.5 5v6.5A1.5 1.5 0 0 0 5 13h2" />
    </svg>
  );
}

export function DownloadIcon(props: IconProps) {
  return (
    <svg {...baseProps} {...props}>
      <path d="M10 3.5v9" />
      <path d="M6.5 9.5L10 13l3.5-3.5" />
      <path d="M4 15.5h12" />
    </svg>
  );
}

export function ExternalLinkIcon(props: IconProps) {
  return (
    <svg {...baseProps} {...props}>
      <path d="M11.5 4H16v4.5" />
      <path d="M9.5 10.5L16 4" />
      <path d="M14.5 11.5v3a1.5 1.5 0 0 1-1.5 1.5H5.5A1.5 1.5 0 0 1 4 14.5V7a1.5 1.5 0 0 1 1.5-1.5h3" />
    </svg>
  );
}

export function MenuIcon(props: IconProps) {
  return (
    <svg {...baseProps} {...props}>
      <path d="M3.5 6h13" />
      <path d="M3.5 10h13" />
      <path d="M3.5 14h13" />
    </svg>
  );
}

export function CloseIcon(props: IconProps) {
  return (
    <svg {...baseProps} {...props}>
      <path d="M5 5l10 10" />
      <path d="M15 5L5 15" />
    </svg>
  );
}

export interface ExportableIconSpec {
  id: string;
  name: string;
  category: 'Navigation' | 'Analysis' | 'Controls';
  svgMarkup: string;
}

export const ICON_PACK_SPECS: ReadonlyArray<ExportableIconSpec> = [
  {
    id: 'role-mobile',
    name: 'Mobile Architecture',
    category: 'Analysis',
    svgMarkup:
      '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#0F172A" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><rect x="6" y="3" width="12" height="18" rx="2"/><line x1="10" y1="17.5" x2="14" y2="17.5"/></svg>',
  },
  {
    id: 'role-backend',
    name: 'Server & Database',
    category: 'Analysis',
    svgMarkup:
      '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#0F172A" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="4" width="16" height="6" rx="1.5"/><rect x="4" y="14" width="16" height="6" rx="1.5"/><line x1="8" y1="7" x2="8.01" y2="7"/><line x1="8" y1="17" x2="8.01" y2="17"/></svg>',
  },
  {
    id: 'skill-matrix',
    name: 'Competency Matrix',
    category: 'Analysis',
    svgMarkup:
      '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#0F172A" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><rect x="3.5" y="4.5" width="17" height="15" rx="1.5"/><line x1="3.5" y1="9.5" x2="20.5" y2="9.5"/><line x1="10" y1="9.5" x2="10" y2="19.5"/></svg>',
  },
  {
    id: 'gap-delta',
    name: 'Gap Comparison Bars',
    category: 'Analysis',
    svgMarkup:
      '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#0F172A" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><line x1="4" y1="6" x2="18" y2="6"/><line x1="4" y1="12" x2="13" y2="12"/><line x1="4" y1="18" x2="20" y2="18"/><line x1="16" y1="4" x2="16" y2="20" stroke="#1D4ED8" stroke-dasharray="2 2"/></svg>',
  },
  {
    id: 'roadmap-dag',
    name: 'Dependency Roadmap',
    category: 'Analysis',
    svgMarkup:
      '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#0F172A" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="10" width="5" height="4" rx="1"/><rect x="16" y="4" width="5" height="4" rx="1"/><rect x="16" y="16" width="5" height="4" rx="1"/><path d="M8 12h4V6h4"/><path d="M12 12v6h4"/></svg>',
  },
  {
    id: 'weekly-budget',
    name: 'Study Schedule Grid',
    category: 'Analysis',
    svgMarkup:
      '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#0F172A" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><rect x="3.5" y="5" width="17" height="15" rx="1.5"/><line x1="3.5" y1="10" x2="20.5" y2="10"/><line x1="8" y1="3" x2="8" y2="6.5"/><line x1="16" y1="3" x2="16" y2="6.5"/></svg>',
  },
  {
    id: 'evidence-link',
    name: 'Verified Evidence',
    category: 'Controls',
    svgMarkup:
      '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#0F172A" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M10 14l-1.5 1.5a3.5 3.5 0 0 1-5-5L6 8a3.5 3.5 0 0 1 5 0"/><path d="M14 10l1.5-1.5a3.5 3.5 0 0 1 5 5L18 16a3.5 3.5 0 0 1-5 0"/></svg>',
  },
  {
    id: 'export-markdown',
    name: 'Export Document',
    category: 'Controls',
    svgMarkup:
      '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#0F172A" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M12 4v10"/><path d="M8 10l4 4 4-4"/><path d="M4 18.5h16"/></svg>',
  },
  {
    id: 'arrow-next',
    name: 'Directional Advance',
    category: 'Navigation',
    svgMarkup:
      '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#0F172A" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><line x1="5" y1="12" x2="19" y2="12"/><polyline points="13 6 19 12 13 18"/></svg>',
  },
  {
    id: 'calibration-check',
    name: 'Benchmark Calibration',
    category: 'Analysis',
    svgMarkup:
      '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#0F172A" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3.5" stroke="#1D4ED8"/><line x1="12" y1="2.5" x2="12" y2="5.5"/><line x1="12" y1="18.5" x2="12" y2="21.5"/></svg>',
  },
  {
    id: 'unknown-state',
    name: 'Unassessed Skill',
    category: 'Controls',
    svgMarkup:
      '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#0F172A" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="8" stroke-dasharray="3 3"/><line x1="9" y1="12" x2="15" y2="12"/></svg>',
  },
  {
    id: 'search-filter',
    name: 'Catalog Search',
    category: 'Navigation',
    svgMarkup:
      '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#0F172A" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="6.5"/><line x1="16" y1="16" x2="20" y2="20"/></svg>',
  },
];
