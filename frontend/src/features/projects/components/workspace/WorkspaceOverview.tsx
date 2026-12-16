import {
  Bot,
  Database,
  ListChecks,
  Workflow,
} from "lucide-react";
import type { Project } from "../../../../types/project";
import { Link } from "react-router-dom";

interface WorkspaceOverviewProps {
  project: Project;
}

export function WorkspaceOverview({
  project,
}: WorkspaceOverviewProps) {
  const isRag = project.architectureType === "RAG";
  const ArchitectureIcon = isRag ? Database : Bot;

  return (
    <div className="mx-auto max-w-6xl space-y-8">
      <section>
        <p className="text-sm font-medium text-blue-600">
          Project workspace
        </p>

        <h1 className="mt-2 text-2xl font-semibold text-slate-900">
          {project.name}
        </h1>

        <p className="mt-2 max-w-3xl text-sm leading-6 text-slate-500">
          {project.description || "No project description provided."}
        </p>
      </section>

      <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <p className="text-sm text-slate-500">Architecture type</p>

          <div className="mt-3 flex items-center gap-3">
            <div
              className={`rounded-lg p-2 ${
                isRag
                  ? "bg-violet-100 text-violet-700"
                  : "bg-blue-100 text-blue-700"
              }`}
            >
              <ArchitectureIcon size={22} />
            </div>

            <p className="font-semibold text-slate-900">
              {project.architectureType}
            </p>
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <p className="text-sm text-slate-500">Specification version</p>
          <p className="mt-3 text-2xl font-semibold text-slate-900">
            {project.specificationVersion}
          </p>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <p className="text-sm text-slate-500">Project status</p>
          <p className="mt-3 text-2xl font-semibold text-slate-900">
            {project.status}
          </p>
        </div>
      </section>

      <section>
        <div className="mb-4">
          <h2 className="text-lg font-semibold text-slate-900">
            Architecture workflow
          </h2>
          <p className="mt-1 text-sm text-slate-500">
            Follow these steps to design your AI architecture.
          </p>
        </div>

        <div className="grid gap-4 md:grid-cols-2">
          <Link
            to={`/projects/${project.id}/steps`}
            className="group rounded-xl border border-slate-200 bg-white p-5 transition hover:border-blue-300 hover:shadow-sm"
          >
            <div className="flex items-center justify-between">
              <div className="rounded-lg bg-blue-50 p-3 text-blue-600">
                <ListChecks size={22} />
              </div>
              <span className="text-sm font-medium text-blue-600 group-hover:translate-x-1">
                Start →
              </span>
            </div>

            <h3 className="mt-4 font-semibold text-slate-900">
              Select architecture steps
            </h3>

            <p className="mt-2 text-sm leading-5 text-slate-500">
              Choose the capabilities and components required
              for your {project.architectureType} project.
            </p>
          </Link>

          <div className="rounded-xl border border-slate-200 bg-white p-5 opacity-70">
            <div className="rounded-lg bg-violet-50 p-3 text-violet-600 w-fit">
              <Workflow size={22} />
            </div>

            <h3 className="mt-4 font-semibold text-slate-900">
              Architecture overview
            </h3>

            <p className="mt-2 text-sm leading-5 text-slate-500">
              Review your architecture diagram after configuring
              the selected steps.
            </p>
            <span className="mt-4 inline-block text-xs text-slate-400">
              Available in a later step
            </span>
          </div>
        </div>
      </section>
    </div>
  );
}
