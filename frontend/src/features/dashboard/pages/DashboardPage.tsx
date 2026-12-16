import { DashboardStats } from "../components/DashboardStats";
import { RecentProjects } from "../components/RecentProjects";
import { WelcomeSection } from "../components/WelcomeSection";
import { mockProjects } from "../data/mock-projects";

export function DashboardPage() {
  return (
    <div className="mx-auto max-w-7xl space-y-8">
      <WelcomeSection />

      <DashboardStats projects={mockProjects} />

      <RecentProjects projects={mockProjects} />
    </div>
  );
}
