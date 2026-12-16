import { CheckCircle2, Circle } from "lucide-react";
import type { ArchitectureNode } from "../../data/architecture-flow";

interface Props {
  node: ArchitectureNode;
  index: number;
  selected: boolean;
  configured: boolean;
  onClick: () => void;
}

export default function ArchitectureNodeCard({
  node,
  index,
  selected,
  configured,
  onClick,
}: Props) {
  return (
    <button
      type="button"
      onClick={onClick}
      aria-pressed={selected}
      className={`w-full max-w-md rounded-xl border p-4 text-left transition ${
        selected
          ? "border-blue-500 bg-blue-50 ring-1 ring-blue-500"
          : "border-slate-200 bg-white hover:border-slate-400"
      }`}
    >
      <div className="flex items-center gap-3">
        <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-slate-100 text-sm font-semibold text-slate-600">
          {index + 1}
        </div>

        <div className="min-w-0 flex-1">
          <p className="font-semibold text-slate-900">{node.title}</p>
          <p className="mt-1 text-xs text-slate-500">{node.category}</p>
        </div>

        {configured ? (
          <CheckCircle2 className="shrink-0 text-emerald-600" size={20} />
        ) : (
          <Circle className="shrink-0 text-slate-300" size={20} />
        )}
      </div>

      <p className="mt-3 text-sm leading-5 text-slate-500">
        {node.description}
      </p>

      <div className="mt-3">
        <span
          className={`rounded-full px-2 py-1 text-xs font-medium ${
            configured
              ? "bg-emerald-50 text-emerald-700"
              : "bg-amber-50 text-amber-700"
          }`}
        >
          {configured ? "Configured" : "Default configuration"}
        </span>
      </div>
    </button>
  );
}
