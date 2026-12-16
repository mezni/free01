import { useMemo } from "react";
import { ArrowLeft, ArrowRight, Workflow } from "lucide-react";
import { Link } from "react-router-dom";

import type { Project } from "../../../types/project";
import { useProjects } from "../context/ProjectsContext";
import { buildArchitectureFlow } from "../data/architecture-flow";
import ArchitectureDiagram from "../components/architecture/ArchitectureDiagram";

interface Props {
  project: Project;
}

export default function ArchitectureOverviewPage({ project }: Props) {
  const { projects } = useProjects();

  // Read the latest project state from context.
  const currentProject =
    projects.find((item) => item.id === project.id) ?? project;

  const nodes = useMemo(
    () =>
      buildArchitectureFlow(
        currentProject.architectureType,
        currentProject.selectedSteps ?? [],
      ),
    [currentProject.architectureType, currentProject.selectedSteps],
  );

  return (
    <div className="space-y-6">
      <div>
        <Link
          to={`/projects/${project.id}/configuration`}
          className="inline-flex items-center gap-2 text-sm text-slate-500 hover:text-slate-900"
        >
          <ArrowLeft size={16} />
          Back to configuration
        </Link>

        <div className="mt-4 flex flex-wrap items-start justify-between gap-4">
          <div>
            <div className="flex items-center gap-2">
              <Workflow size={22} className="text-blue-600" />
              <h1 className="text-2xl font-semibold text-slate-900">
                Architecture Overview
              </h1>
            </div>

            <p className="mt-2 text-sm text-slate-500">
              Review the components and configuration of {currentProject.name}.
            </p>
          </div>

          <span className="rounded-full bg-blue-50 px-3 py-1 text-sm font-medium text-blue-700">
            {currentProject.architectureType}
          </span>
        </div>
      </div>

      <div className="grid gap-4 sm:grid-cols-3">
        <div className="rounded-xl border border-slate-200 bg-white p-4">
          <p className="text-sm text-slate-500">Architecture type</p>
          <p className="mt-2 text-lg font-semibold text-slate-900">
            {currentProject.architectureType}
          </p>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-4">
          <p className="text-sm text-slate-500">Selected components</p>
          <p className="mt-2 text-lg font-semibold text-slate-900">
            {nodes.length}
          </p>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-4">
          <p className="text-sm text-slate-500">Specification version</p>
          <p className="mt-2 text-lg font-semibold text-slate-900">
            {currentProject.specificationVersion}
          </p>
        </div>
      </div>

      <ArchitectureDiagram
        projectId={currentProject.id}
        architectureType={currentProject.architectureType}
        nodes={nodes}
        configurations={currentProject.stepConfigurations ?? {}}
      />

      <div className="flex justify-end border-t border-slate-200 pt-5">
        <Link
          to={`/projects/${project.id}/validation`}
          className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-medium text-white hover:bg-blue-700"
        >
          Continue to validation
          <ArrowRight size={16} />
        </Link>
      </div>
    </div>
  );
}
