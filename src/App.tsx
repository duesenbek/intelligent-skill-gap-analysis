import { useMemo, useState } from 'react';
import {
  ROLE_PROFILES,
  getDefaultRatingsForRole,
  type RoleSlug,
  type ScoringMethod,
  type SkillRatingInput,
} from './domain/roles';
import { computeGapAnalysis, exportRoadmapMarkdown } from './domain/analysisEngine';
import { Sidebar, type WorkspaceSection } from './components/Sidebar';
import { TopBar } from './components/TopBar';
import { RoleSelectionView } from './components/RoleSelectionView';
import { SkillMatrixView } from './components/SkillMatrixView';
import { GapAuditView } from './components/GapAuditView';
import { RoadmapView } from './components/RoadmapView';
import { AssetKitView } from './components/AssetKitView';

export function App() {
  const [activeSection, setActiveSection] = useState<WorkspaceSection>('roles');
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [selectedRoleSlug, setSelectedRoleSlug] = useState<RoleSlug>(
    'junior-flutter-developer'
  );
  const [scoringMethod, setScoringMethod] = useState<ScoringMethod>('weighted_gap_v1');
  const [hoursPerWeek, setHoursPerWeek] = useState<number>(10);

  const [ratingsByRole, setRatingsByRole] = useState<
    Record<RoleSlug, Record<string, SkillRatingInput>>
  >(() => ({
    'junior-flutter-developer': getDefaultRatingsForRole(ROLE_PROFILES[0], 'student'),
    'junior-backend-developer': getDefaultRatingsForRole(ROLE_PROFILES[1], 'student'),
  }));

  const selectedRole = useMemo(
    () =>
      ROLE_PROFILES.find((role) => role.slug === selectedRoleSlug) ?? ROLE_PROFILES[0],
    [selectedRoleSlug]
  );

  const currentRatings = ratingsByRole[selectedRole.slug];

  const analysis = useMemo(
    () => computeGapAnalysis(selectedRole, currentRatings, scoringMethod, hoursPerWeek),
    [selectedRole, currentRatings, scoringMethod, hoursPerWeek]
  );

  const handleUpdateRating = (skillId: string, next: SkillRatingInput) => {
    setRatingsByRole((prev) => ({
      ...prev,
      [selectedRole.slug]: {
        ...prev[selectedRole.slug],
        [skillId]: next,
      },
    }));
  };

  const handleApplyPreset = (preset: 'student' | 'graduate') => {
    setRatingsByRole((prev) => ({
      ...prev,
      [selectedRole.slug]: getDefaultRatingsForRole(selectedRole, preset),
    }));
  };

  const triggerDownload = (filename: string, content: string, mimeType: string) => {
    const blob = new Blob([content], { type: mimeType });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(url);
  };

  const handleDownloadMarkdown = () => {
    const markdown = exportRoadmapMarkdown(analysis);
    triggerDownload(
      `careerlens-roadmap-${selectedRole.slug}.md`,
      markdown,
      'text/markdown;charset=utf-8'
    );
  };

  const handleDownloadTokens = () => {
    const link = document.createElement('a');
    link.href = '/assets/tokens/design-tokens.json';
    link.download = 'careerlens-design-tokens.json';
    document.body.appendChild(link);
    link.click();
    link.remove();
  };

  const handleTopBarPrimaryAction = () => {
    switch (activeSection) {
      case 'roles':
        setActiveSection('skills');
        break;
      case 'skills':
        setActiveSection('audit');
        break;
      case 'audit':
        setActiveSection('roadmap');
        break;
      case 'roadmap':
        handleDownloadMarkdown();
        break;
      case 'assets':
        handleDownloadTokens();
        break;
    }
  };

  return (
    <div className="min-h-screen flex bg-[#F8F9FB] text-[#0F172A]">
      <Sidebar
        activeSection={activeSection}
        selectedRoleTitle={selectedRole.title}
        readinessScore={analysis.readinessScore}
        mobileOpen={mobileMenuOpen}
        onSelectSection={setActiveSection}
        onCloseMobile={() => setMobileMenuOpen(false)}
      />

      <div className="flex min-w-0 flex-1 flex-col">
        <TopBar
          activeSection={activeSection}
          roleTitle={selectedRole.title}
          onOpenMobileMenu={() => setMobileMenuOpen(true)}
          onPrimaryAction={handleTopBarPrimaryAction}
        />

        <main className="mx-auto w-full max-w-[1120px] flex-1 px-4 py-8 sm:px-8 sm:py-10">
          {activeSection === 'roles' && (
            <RoleSelectionView
              roles={ROLE_PROFILES}
              selectedSlug={selectedRoleSlug}
              onSelectRole={setSelectedRoleSlug}
              onContinue={() => setActiveSection('skills')}
            />
          )}

          {activeSection === 'skills' && (
            <SkillMatrixView
              role={selectedRole}
              ratings={currentRatings}
              scoringMethod={scoringMethod}
              hoursPerWeek={hoursPerWeek}
              onUpdateRating={handleUpdateRating}
              onApplyPreset={handleApplyPreset}
              onChangeScoringMethod={setScoringMethod}
              onChangeHoursPerWeek={setHoursPerWeek}
              onBack={() => setActiveSection('roles')}
              onContinue={() => setActiveSection('audit')}
            />
          )}

          {activeSection === 'audit' && (
            <GapAuditView
              analysis={analysis}
              onChangeScoringMethod={setScoringMethod}
              onBack={() => setActiveSection('skills')}
              onContinue={() => setActiveSection('roadmap')}
            />
          )}

          {activeSection === 'roadmap' && (
            <RoadmapView
              analysis={analysis}
              onBack={() => setActiveSection('audit')}
              onDownloadMarkdown={handleDownloadMarkdown}
            />
          )}

          {activeSection === 'assets' && <AssetKitView />}
        </main>
      </div>
    </div>
  );
}

export default App;
