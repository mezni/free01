import {
  ArrowRight,
  Bot,
  Database,
  FolderPlus,
} from "lucide-react";
import { useNavigate } from "react-router-dom";
import type { Project } from "../../../types/project";

interface RecentProjectsProps {
  projects: Project[];
}

function StatusBadge({ status }: { status: Project["status"] }) {
  const styles: Record<Project["status"], string> = {
    Draft: "bg-slate-100 text-slate-600",
    "In Progress": "bg-amber-50 text-amber-700",
    Ready: "bg-emerald-50 text-emerald-700",
  };

  return (
    <span className={`rounded-full px-2.5 py-1 text-xs font-medium ${styles[status]}`}>
      {status}
    </span>
  );
}

function ArchitectureBadge({
  type,
}: {
  type: Project["architectureType"];
}) {
  const isRag = type === "RAG";
  const Icon = isRag ? Database : Bot;

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-md px-2 py-1 text-xs font-medium ${
        isRag
          ? "bg-violet-50 text-violet-700"
          : "bg-blue-50 text-blue-700"
      }`}
    >
      <Icon size={14} />
      {type}
    </span>
  );
}

export function RecentProjects({ projects }: RecentProjectsProps) {
  const navigate = useNavigate();

  return (
    <section className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
      <div className="flex items-center justify-between border-b border-slate-200 px-5 py-4">
        <div>
          <h2 className="font-semibold text-slate-900">Recent Projects</h2>
          <p className="mt-1 text-sm text-slate-500">
            Your latest architecture work
          </p>
        </div>

        <button
          onClick={() => navigate("/projects")}
          className="inline-flex items-center gap-1.5 text-sm font-medium text-blue-600 hover:text-blue-700"
        >
          View all
          <ArrowRight size={16} />
        </button>
      </div>

      {projects.length === 0 ? (
        <div className="flex flex-col items-center px-5 py-14 text-center">
          <div className="rounded-full bg-slate-100 p-4 text-slate-500">
            <FolderPlus size={25} />
          </div>

          <h3 className="mt-4 font-semibold text-slate-900">
            No projects yet
          </h3>

          <p className="mt-2 max-w-sm text-sm text-slate-500">
            Create your first AI architecture project to get started.
          </p>

          <button
            onClick={() => navigate("/projects/new")}
            className="mt-5 rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700"
          >
            Create your first project
          </button>
        </div>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
              <tr>
                <th className="px-5 py-3 font-medium">Project</th>
                <th className="px-5 py-3 font-medium">Architecture</th>
                <th className="px-5 py-3 font-medium">Status</th>
                <th className="px-5 py-3 font-medium">Version</th>
                <th className="px-5 py-3 font-medium">Updated</th>
              </tr>
            </thead>

            <tbody className="divide-y divide-slate-100">
              {projects.map((project) => (
                <tr
                  key={project.id}
                  className="transition hover:bg-slate-50"
                >
                  <td className="min-w-64 px-5 py-4">
                    <p className="font-medium text-slate-900">
                      {project.name}
                    </p>
                    <p className="mt-1 max-w-xs truncate text-xs text-slate-500">
                      {project.description}
                    </p>
                  </td>

                  <td className="whitespace-nowrap px-5 py-4">
                    <ArchitectureBadge type={project.architectureType} />
                  </td>

                  <td className="whitespace-nowrap px-5 py-4">
                    <StatusBadge status={project.status} />
                  </td>

                  <td className="whitespace-nowrap px-5 py-4 font-mono text-xs text-slate-600">
                    {project.specificationVersion}
                  </td>

                  <td className="whitespace-nowrap px-5 py-4 text-xs text-slate-500">
                    {new Date(`${project.updatedAt}T00:00:00`).toLocaleDateString()}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
