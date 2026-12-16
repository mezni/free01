import { DashboardStats } from "../components/DashboardStats";
import { RecentProjects } from "../components/RecentProjects";
import { WelcomeSection } from "../components/WelcomeSection";
import { useProjects } from "../../projects/context/ProjectsContext";

export function DashboardPage() {
  const { projects } = useProjects();

  return (
    <div className="mx-auto max-w-7xl space-y-8">
      <WelcomeSection />
      <DashboardStats projects={projects} />
      <RecentProjects projects={projects.slice(0, 5)} />
    </div>
  );
}
