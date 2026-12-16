import { useMemo, useState } from "react";
import { ArrowLeft, ArrowRight, Save } from "lucide-react";
import { Link, useNavigate } from "react-router-dom";

import type {
  ConfigurationValue,
  Project,
  StepConfiguration,
  StepConfigurationSchema,
} from "../../../types/project";

import { useProjects } from "../context/ProjectsContext";
import { stepConfigurationSchemas } from "../data/step-configurations";
import ConfigurationField from "../components/configuration/ConfigurationField";

interface Props {
  project: Project;
}

export default function ProjectConfigurationPage({ project }: Props) {
  const navigate = useNavigate();
  const { updateStepConfiguration } = useProjects();

  const selectedSchemas = useMemo(
    () =>
      project.selectedSteps.flatMap((stepId) => {
        const schema = stepConfigurationSchemas[stepId];

        return schema ? [{ id: stepId, schema }] : [];
      }),
    [project.selectedSteps],
  );

  const [activeStepId, setActiveStepId] = useState(
    selectedSchemas[0]?.id ?? "",
  );

  const [configurations, setConfigurations] = useState<
    Record<string, StepConfiguration>
  >(() => {
    const initial: Record<string, StepConfiguration> = {};

    selectedSchemas.forEach(({ id, schema }) => {
      const defaults = Object.fromEntries(
        schema.fields.map((field) => [field.name, field.defaultValue]),
      );

      initial[id] = {
        ...defaults,
        ...project.stepConfigurations?.[id],
      };
    });

    return initial;
  });

  const activeItem = selectedSchemas.find(
    (item) => item.id === activeStepId,
  );

  const updateField = (
    stepId: string,
    fieldName: string,
    value: ConfigurationValue,
  ) => {
    setConfigurations((current) => ({
      ...current,
      [stepId]: {
        ...current[stepId],
        [fieldName]: value,
      },
    }));
  };

  const handleSave = () => {
    Object.entries(configurations).forEach(([stepId, configuration]) => {
      updateStepConfiguration(project.id, stepId, configuration);
    });

    navigate(`/projects/${project.id}/architecture`);
  };

  if (selectedSchemas.length === 0) {
    return (
      <div className="rounded-xl border border-slate-200 bg-white p-8 text-center">
        <h2 className="text-lg font-semibold text-slate-900">
          No architecture steps selected
        </h2>
        <p className="mt-2 text-sm text-slate-500">
          Select the capabilities you need before configuring your architecture.
        </p>
        <Link
          to={`/projects/${project.id}/steps`}
          className="mt-5 inline-flex rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700"
        >
          Select architecture steps
        </Link>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <Link
          to={`/projects/${project.id}/steps`}
          className="inline-flex items-center gap-2 text-sm text-slate-500 hover:text-slate-900"
        >
          <ArrowLeft size={16} />
          Back to selected steps
        </Link>

        <div className="mt-4">
          <h1 className="text-2xl font-semibold text-slate-900">
            Configure Architecture
          </h1>
          <p className="mt-2 text-sm text-slate-500">
            Configure the capabilities selected for {project.name}.
          </p>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-[260px_minmax(0,1fr)]">
        <aside className="h-fit rounded-xl border border-slate-200 bg-white p-3">
          <h2 className="px-3 py-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
            Selected capabilities
          </h2>

          <nav className="space-y-1">
            {selectedSchemas.map(({ id }, index) => (
              <button
                key={id}
                type="button"
                onClick={() => setActiveStepId(id)}
                className={`w-full rounded-lg px-3 py-3 text-left transition ${
                  activeStepId === id
                    ? "bg-blue-50 text-blue-700"
                    : "text-slate-600 hover:bg-slate-50"
                }`}
              >
                <span className="block text-xs text-slate-400">
                  Step {index + 1}
                </span>
                <span className="mt-1 block text-sm font-medium">
                  {selectedSchemas[index].schema.title}
                </span>
              </button>
            ))}
          </nav>
        </aside>

        <section className="rounded-xl border border-slate-200 bg-white p-6">
          {activeItem && (
            <>
              <div className="border-b border-slate-200 pb-5">
                <h2 className="text-lg font-semibold text-slate-900">
                  {activeItem.schema.title}
                </h2>
                <p className="mt-1 text-sm text-slate-500">
                  {activeItem.schema.description}
                </p>
              </div>

              <div className="mt-6 grid gap-5 md:grid-cols-2">
                {activeItem.schema.fields.map((field) => (
                  <div
                    key={field.name}
                    className={
                      field.type === "textarea" ? "md:col-span-2" : ""
                    }
                  >
                    <ConfigurationField
                      field={field}
                      value={
                        configurations[activeItem.id]?.[field.name] ??
                        field.defaultValue
                      }
                      onChange={(value) =>
                        updateField(activeItem.id, field.name, value)
                      }
                    />
                  </div>
                ))}
              </div>

              <div className="mt-8 flex flex-wrap justify-between gap-3 border-t border-slate-200 pt-5">
                <button
                  type="button"
                  disabled={
                    selectedSchemas.findIndex(
                      (item) => item.id === activeStepId,
                    ) === 0
                  }
                  onClick={() => {
                    const index = selectedSchemas.findIndex(
                      (item) => item.id === activeStepId,
                    );
                    setActiveStepId(selectedSchemas[index - 1].id);
                  }}
                  className="inline-flex items-center gap-2 rounded-lg border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 disabled:cursor-not-allowed disabled:opacity-40"
                >
                  <ArrowLeft size={16} />
                  Previous
                </button>

                <button
                  type="button"
                  disabled={
                    selectedSchemas.findIndex(
                      (item) => item.id === activeStepId,
                    ) === selectedSchemas.length - 1
                  }
                  onClick={() => {
                    const index = selectedSchemas.findIndex(
                      (item) => item.id === activeStepId,
                    );
                    setActiveStepId(selectedSchemas[index + 1].id);
                  }}
                  className="inline-flex items-center gap-2 rounded-lg bg-slate-100 px-4 py-2 text-sm font-medium text-slate-700 disabled:cursor-not-allowed disabled:opacity-40"
                >
                  Next
                  <ArrowRight size={16} />
                </button>
              </div>
            </>
          )}
        </section>
      </div>

      <div className="flex justify-end border-t border-slate-200 pt-5">
        <button
          type="button"
          onClick={handleSave}
          className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-medium text-white hover:bg-blue-700"
        >
          <Save size={16} />
          Save configuration
        </button>
      </div>
    </div>
  );
}