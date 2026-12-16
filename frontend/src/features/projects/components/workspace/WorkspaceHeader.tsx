import { ArrowLeft, ExternalLink } from "lucide-react";
import { useNavigate } from "react-router-dom";
import type { ArchitectureType } from "../../../../types/project";

interface WorkspaceHeaderProps {
  projectName: string;
  architectureType: ArchitectureType;
  specificationVersion: string;
}

export function WorkspaceHeader({
  projectName,
  architectureType,
  specificationVersion,
}: WorkspaceHeaderProps) {
  const navigate = useNavigate();

  return (
    <header className="flex min-h-16 flex-wrap items-center justify-between gap-3 border-b border-slate-200 bg-white px-4 py-3 sm:px-6">
      <div className="flex min-w-0 items-center gap-3">
        <button
          onClick={() => navigate("/projects")}
          aria-label="Back to projects"
          className="rounded-lg p-2 text-slate-500 hover:bg-slate-100"
        >
          <ArrowLeft size={18} />
        </button>

        <div className="min-w-0">
          <p className="truncate text-sm font-semibold text-slate-900">
            {projectName}
          </p>
          <p className="text-xs text-slate-500">
            {architectureType} · Specification {specificationVersion}
          </p>
        </div>
      </div>

      <div className="flex items-center gap-2">
        <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-medium text-slate-600">
          Draft
        </span>

        <button
          type="button"
          disabled
          title="Preview will be available in a later step"
          className="inline-flex cursor-not-allowed items-center gap-2 rounded-lg border border-slate-200 px-3 py-2 text-xs font-medium text-slate-400"
        >
          <ExternalLink size={14} />
          Preview
        </button>
      </div>
    </header>
  );
}
