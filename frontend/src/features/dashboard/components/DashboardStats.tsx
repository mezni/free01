import {
  Bot,
  Database,
  FolderKanban,
  type LucideIcon,
} from "lucide-react";
import type { Project } from "../../../types/project";

interface DashboardStatsProps {
  projects: Project[];
}

interface StatCardProps {
  label: string;
  value: number;
  description: string;
  icon: LucideIcon;
  iconClass: string;
}

function StatCard({
  label,
  value,
  description,
  icon: Icon,
  iconClass,
}: StatCardProps) {
  return (
    <div className="rounded-lg border border-slate-200 bg-white p-3 shadow-sm">
      <div className="flex items-start justify-between">
        <div>
          <p className="text-xs font-medium text-slate-500">{label}</p>
          <p className="mt-1 text-xl font-semibold tracking-tight text-slate-900">
            {value}
          </p>
        </div>

        <div className={`rounded-md p-1.5 ${iconClass}`}>
          <Icon size={16} />
        </div>
      </div>

      <p className="mt-2 text-xxs text-slate-500">{description}</p>
    </div>
  );
}

export function DashboardStats({ projects }: DashboardStatsProps) {
  const ragCount = projects.filter(
    (project) => project.architectureType === "RAG",
  ).length;

  const agenticCount = projects.filter(
    (project) => project.architectureType === "Agentic",
  ).length;

  return (
    <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3">
      <StatCard
        label="Total Projects"
        value={projects.length}
        description="All your architecture projects"
        icon={FolderKanban}
        iconClass="bg-blue-50 text-blue-600"
      />

      <StatCard
        label="RAG Projects"
        value={ragCount}
        description="Retrieval-augmented generation"
        icon={Database}
        iconClass="bg-violet-50 text-violet-600"
      />

      <StatCard
        label="Agentic Projects"
        value={agenticCount}
        description="Agent-based AI systems"
        icon={Bot}
        iconClass="bg-emerald-50 text-emerald-600"
      />
    </section>
  );
}
