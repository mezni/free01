import { ArrowLeft, Bot, Database } from "lucide-react";
import { NavLink, useNavigate } from "react-router-dom";
import { workspaceSteps } from "../../data/workspace-steps";
import type { ArchitectureType } from "../../../../types/project";

interface WorkspaceSidebarProps {
  projectId: string;
  architectureType: ArchitectureType;
  projectName: string;
}

export function WorkspaceSidebar({
  projectId,
  architectureType,
  projectName,
}: WorkspaceSidebarProps) {
  const navigate = useNavigate();

  const isRag = architectureType === "RAG";
  const ArchitectureIcon = isRag ? Database : Bot;

  return (
    <aside className="flex w-full flex-col border-r border-slate-200 bg-white lg:w-64 lg:shrink-0">
      <div className="border-b border-slate-200 p-4">
        <button
          onClick={() => navigate("/projects")}
          className="mb-4 inline-flex items-center gap-2 text-xs font-medium text-slate-500 hover:text-slate-900"
        >
          <ArrowLeft size={15} />
          Back to Projects
        </button>

        <div className="flex items-start gap-3">
          <div
            className={`rounded-lg p-2 ${
              isRag
                ? "bg-violet-100 text-violet-700"
                : "bg-blue-100 text-blue-700"
            }`}
          >
            <ArchitectureIcon size={20} />
          </div>

          <div className="min-w-0">
            <h2 className="truncate text-sm font-semibold text-slate-900">
              {projectName}
            </h2>
            <p className="mt-1 text-xs text-slate-500">
              {architectureType} Architecture
            </p>
          </div>
        </div>
      </div>

      <nav className="flex-1 space-y-1 overflow-y-auto p-3">
        <p className="mb-3 px-3 text-xs font-semibold uppercase tracking-wider text-slate-400">
          Project workflow
        </p>

        {workspaceSteps.map((step, index) => {
          const Icon = step.icon;

          return (
            <NavLink
              key={step.id}
              to={`/projects/${projectId}/${step.id}`}
              className={({ isActive }) =>
                `flex items-start gap-3 rounded-lg px-3 py-3 transition ${
                  isActive
                    ? "bg-blue-50 text-blue-700"
                    : "text-slate-500 hover:bg-slate-50 hover:text-slate-900"
                }`
              }
            >
              <div className="mt-0.5">
                <Icon size={18} />
              </div>

              <div className="min-w-0">
                <p className="text-sm font-medium">{step.label}</p>
                <p className="mt-0.5 text-xs opacity-70">
                  {step.description}
                </p>
              </div>
              <span className="ml-auto text-xs opacity-50">
                {index + 1}
              </span>
            </NavLink>
          );
        })}
      </nav>

      <div className="border-t border-slate-200 p-4">
        <div className="rounded-lg bg-slate-50 p-3">
          <p className="text-xs font-medium text-slate-700">
            Specification
          </p>
          <p className="mt-1 text-xs text-slate-500">
            Version 1.0 · Draft
          </p>
        </div>
      </div>
    </aside>
  );
}
