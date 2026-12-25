import appIconImg from '../assets/images/careerlens_icon_v2_1798033804155.jpg';
import skillBlocksImg from '../assets/images/shape_skill_blocks_1798033102152.jpg';
import roadmapTracksImg from '../assets/images/shape_roadmap_tracks_1798033099748.jpg';
import calibrationDialImg from '../assets/images/shape_calibration_dial_1798033099924.jpg';

export interface StudioAssetItem {
  id: string;
  name: string;
  category: 'Brand Icon' | 'Geometric Shape';
  aspectLabel: string;
  usage: string;
  src: string;
  filename: string;
}

export interface VectorAssetItem {
  id: string;
  name: string;
  category: 'Brand Mark' | 'Geometric Primitive';
  path: string;
  filename: string;
  usage: string;
}

export const STUDIO_ASSETS: ReadonlyArray<StudioAssetItem> = [
  {
    id: 'app-icon',
    name: 'CareerLens App Icon',
    category: 'Brand Icon',
    aspectLabel: '1:1',
    usage: 'Primary product mark, favicon base, social card emblem',
    src: appIconImg,
    filename: 'careerlens-app-icon.jpg',
  },
  {
    id: 'skill-blocks',
    name: 'Stepped Proficiency Blocks',
    category: 'Geometric Shape',
    aspectLabel: '4:3',
    usage: 'Role benchmark cards and competency progression headers',
    src: skillBlocksImg,
    filename: 'careerlens-shape-skill-blocks.jpg',
  },
  {
    id: 'roadmap-tracks',
    name: 'Architectural Roadmap Bridges',
    category: 'Geometric Shape',
    aspectLabel: '16:9',
    usage: 'Sequenced learning pathway banners and milestone headers',
    src: roadmapTracksImg,
    filename: 'careerlens-shape-roadmap-tracks.jpg',
  },
  {
    id: 'calibration-dial',
    name: 'Concentric Calibration Rings',
    category: 'Geometric Shape',
    aspectLabel: '4:3',
    usage: 'Gap audit calibration and benchmark alignment visuals',
    src: calibrationDialImg,
    filename: 'careerlens-shape-calibration-dial.jpg',
  },
];

export const VECTOR_ASSETS: ReadonlyArray<VectorAssetItem> = [
  {
    id: 'brand-mark-svg',
    name: 'Calibrated Progression Mark',
    category: 'Brand Mark',
    path: '/assets/brand/careerlens-mark.svg',
    filename: 'careerlens-mark.svg',
    usage: 'Favicon, collapsed navigation mark, 16px-64px square slots',
  },
  {
    id: 'brand-wordmark-svg',
    name: 'Horizontal Wordmark Lockup',
    category: 'Brand Mark',
    path: '/assets/brand/careerlens-wordmark.svg',
    filename: 'careerlens-wordmark.svg',
    usage: 'Navigation header, documentation covers, PDF exports',
  },
  {
    id: 'shape-progression-svg',
    name: 'Stepped Progression Grid',
    category: 'Geometric Primitive',
    path: '/assets/shapes/stepped-progression.svg',
    filename: 'stepped-progression.svg',
    usage: 'Role profile headers and empty-state structural frames',
  },
  {
    id: 'shape-reticle-svg',
    name: 'Calibration Reticle',
    category: 'Geometric Primitive',
    path: '/assets/shapes/calibration-reticle.svg',
    filename: 'calibration-reticle.svg',
    usage: 'Diagnostic check and readiness alignment accents',
  },
  {
    id: 'shape-lattice-svg',
    name: 'Dependency DAG Lattice',
    category: 'Geometric Primitive',
    path: '/assets/shapes/dependency-lattice.svg',
    filename: 'dependency-lattice.svg',
    usage: 'Prerequisite graph illustration and roadmap empty states',
  },
];

export const COLOR_SWATCHES: ReadonlyArray<{
  token: string;
  hex: string;
  role: string;
}> = [
  { token: 'color.canvas', hex: '#F8F9FB', role: 'Primary neutral canvas (60%)' },
  { token: 'color.surface', hex: '#FFFFFF', role: 'Flat structural container (30%)' },
  { token: 'color.surfaceSubtle', hex: '#F1F3F6', role: 'Tonal inset & hover rows' },
  { token: 'color.borderHairline', hex: '#E4E7EC', role: '1px structural hairline' },
  { token: 'color.inkPrimary', hex: '#0F172A', role: 'Primary text & numerals' },
  { token: 'color.inkSecondary', hex: '#475569', role: 'Body copy & descriptions' },
  { token: 'color.accentCobalt', hex: '#1D4ED8', role: 'Primary action accent (10%)' },
  { token: 'color.semanticSatisfied', hex: '#15803D', role: 'Met benchmark target' },
  { token: 'color.semanticModerate', hex: '#B45309', role: '1-level skill deficit' },
  { token: 'color.semanticCritical', hex: '#B91C1C', role: '2+ level critical deficit' },
];
