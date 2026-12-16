import { Settings2 } from "lucide-react";
import { Link } from "react-router-dom";

import type { ArchitectureNode } from "../../data/architecture-flow";
import type { StepConfiguration } from "../../../../types/project";
import { stepConfigurationSchemas } from "../../data/step-configurations";

interface Props {
  projectId: string;
  node: ArchitectureNode | null;
  configuration: StepConfiguration | undefined;
}

export default function ArchitectureDetailsPanel({
  projectId,
  node,
  configuration,
}: Props) {
  if (!node) {
    return (
      <aside className="rounded-xl border border-slate-200 bg-white p-6">
        <h2 className="font-semibold text-slate-900">Component details</h2>
        <p className="mt-2 text-sm text-slate-500">
          Select a component in the architecture diagram to inspect its details.
        </p>
      </aside>
    );
  }

  const schema = stepConfigurationSchemas[node.id];

  return (
    <aside className="h-fit rounded-xl border border-slate-200 bg-white p-5">
      <div className="flex items-center gap-2">
        <Settings2 size={18} className="text-slate-500" />
        <h2 className="font-semibold text-slate-900">Component details</h2>
      </div>

      <div className="mt-5">
        <p className="text-xs font-medium uppercase tracking-wide text-slate-400">
          {node.category}
        </p>
        <h3 className="mt-1 text-lg font-semibold text-slate-900">
          {node.title}
        </h3>
        <p className="mt-2 text-sm leading-6 text-slate-500">
          {node.description}
        </p>
      </div>

      <div className="mt-5 border-t border-slate-100 pt-4">
        <h4 className="text-sm font-semibold text-slate-800">
          Configuration
        </h4>

        {schema?.fields.length ? (
          <dl className="mt-3 space-y-3">
            {schema.fields.map((field) => {
              const value =
                configuration?.[field.name] ?? field.defaultValue;

              return (
                <div key={field.name}>
                  <dt className="text-xs text-slate-500">{field.label}</dt>
                  <dd className="mt-1 break-words text-sm font-medium text-slate-800">
                    {typeof value === "boolean"
                      ? value
                        ? "Enabled"
                        : "Disabled"
                      : String(value)}
                  </dd>
                </div>
              );
            })}
          </dl>
        ) : (
          <p className="mt-2 text-sm text-slate-500">
            No configuration schema is available for this component.
          </p>
        )}
      </div>

      <Link
        to={`/projects/${projectId}/configuration`}
        className="mt-5 inline-flex w-full items-center justify-center gap-2 rounded-lg border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
      >
        <Settings2 size={16} />
        Edit configuration
      </Link>
    </aside>
  );
}
