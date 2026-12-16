import { useState } from "react";
import { Check, ArrowLeft, Save } from "lucide-react";
import { Link, useNavigate } from "react-router-dom";

import type { Project } from "../../../types/project";
import { useProjects } from "../context/ProjectsContext";
import { ragSteps, agenticSteps } from "../data/architecture-steps";

interface Props {
  project: Project;
}

export default function SelectArchitectureStepsPage({ project }: Props) {
  const navigate = useNavigate();
  const { updateSelectedSteps } = useProjects();

  const availableSteps =
    project.architectureType === "RAG" ? ragSteps : agenticSteps;

  const [selectedSteps, setSelectedSteps] = useState<string[]>(
    project.selectedSteps ?? [],
  );

  const toggleStep = (stepId: string) => {
    setSelectedSteps((current) =>
      current.includes(stepId)
        ? current.filter((id) => id !== stepId)
        : [...current, stepId],
    );
  };

  const selectRecommended = () => {
    setSelectedSteps(
      availableSteps
        .filter((step) => step.recommended)
        .map((step) => step.id),
    );
  };

  const handleSave = () => {
    updateSelectedSteps(project.id, selectedSteps);
    navigate(`/projects/${project.id}/configuration`);
  };

  return (
    <div className="space-y-6">
      <div>
        <Link
          to={`/projects/${project.id}/overview`}
          className="mb-4 inline-flex items-center gap-2 text-sm text-slate-500 hover:text-slate-900"
        >
          <ArrowLeft size={16} />
          Back to overview
        </Link>

        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <h1 className="text-2xl font-semibold text-slate-900">
              Select Architecture Steps
            </h1>
            <p className="mt-2 text-sm text-slate-500">
              Choose the capabilities required for your {project.architectureType} architecture.
              You can configure each selected capability later.
            </p>
          </div>

          <span className="rounded-full bg-blue-50 px-3 py-1 text-sm font-medium text-blue-700">
            {project.architectureType}
          </span>
        </div>
      </div>

      <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-200 bg-white p-4">
        <div>
          <p className="font-medium text-slate-900">
            {selectedSteps.length} of {availableSteps.length} steps selected
          </p>
          <p className="mt-1 text-sm text-slate-500">
            Recommended steps provide a useful starting point.
          </p>
        </div>

        <div className="flex gap-2">
          <button
            type="button"
            onClick={selectRecommended}
            className="rounded-lg border border-slate-300 px-3 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
          >
            Select recommended
          </button>

          <button
            type="button"
            onClick={() => setSelectedSteps([])}
            className="rounded-lg border border-slate-300 px-3 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
          >
            Clear all
          </button>
        </div>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        {availableSteps.map((step) => {
          const isSelected = selectedSteps.includes(step.id);

          return (
            <button
              key={step.id}
              type="button"
              aria-pressed={isSelected}
              onClick={() => toggleStep(step.id)}
              className={`rounded-xl border p-5 text-left transition ${
                isSelected
                  ? "border-blue-500 bg-blue-50/50 ring-1 ring-blue-500"
                  : "border-slate-200 bg-white hover:border-slate-400"
              }`}
            >
              <div className="flex items-start justify-between gap-3">
                <div>
                  <div className="flex flex-wrap items-center gap-2">
                    <h3 className="font-semibold text-slate-900">
                      {step.name}
                    </h3>

                    {step.recommended && (
                      <span className="rounded-full bg-emerald-50 px-2 py-0.5 text-xs font-medium text-emerald-700">
                        Recommended
                      </span>
                    )}
                  </div>

                  <p className="mt-2 text-sm leading-6 text-slate-500">
                    {step.description}
                  </p>
                </div>

                <span
                  className={`flex h-6 w-6 shrink-0 items-center justify-center rounded-md border ${
                    isSelected
                      ? "border-blue-600 bg-blue-600 text-white"
                      : "border-slate-300 bg-white text-transparent"
                  }`}
                >
                  <Check size={15} />
                </span>
              </div>
            </button>
          );
        })}
      </div>

      <div className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-200 pt-5">
        <p className="text-sm text-slate-500">
          Your selection will be saved with this project.
        </p>

        <button
          type="button"
          onClick={handleSave}
          className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-medium text-white hover:bg-blue-700"
        >
          <Save size={16} />
          Save and continue
        </button>
      </div>
    </div>
  );
}