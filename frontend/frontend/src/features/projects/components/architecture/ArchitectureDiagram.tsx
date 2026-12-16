import { useState } from "react";
import { ArrowDown } from "lucide-react";

import type { ArchitectureNode } from "../../data/architecture-flow";
import type { StepConfiguration } from "../../../../types/project";
import ArchitectureNodeCard from "./ArchitectureNodeCard";
import ArchitectureDetailsPanel from "./ArchitectureDetailsPanel";

interface Props {
  projectId: string;
  architectureType: "RAG" | "Agentic";
  nodes: ArchitectureNode[];
  configurations: Record<string, StepConfiguration>;
}

export default function ArchitectureDiagram({
  projectId,
  architectureType,
  nodes,
  configurations,
}: Props) {
  const [selectedNodeId, setSelectedNodeId] = useState<string | null>(
    nodes[0]?.id ?? null,
  );

  const selectedNode =
    nodes.find((node) => node.id === selectedNodeId) ?? null;

  return (
    <div className="grid gap-6 xl:grid-cols-[minmax(0,1fr)_340px]">
      <section className="rounded-xl border border-slate-200 bg-slate-50 p-5">
        <div className="mb-6">
          <h2 className="font-semibold text-slate-900">
            {architectureType} architecture flow
          </h2>
          <p className="mt-1 text-sm text-slate-500">
            Select a component to inspect its configuration.
          </p>
        </div>

        {nodes.length === 0 ? (
          <div className="rounded-lg border border-dashed border-slate-300 bg-white p-8 text-center">
            <p className="font-medium text-slate-800">
              No architecture components
            </p>
            <p className="mt-2 text-sm text-slate-500">
              Select architecture steps before reviewing the diagram.
            </p>
          </div>
        ) : (
          <div className="flex flex-col items-center">
            {nodes.map((node, index) => (
              <div
                key={node.id}
                className="flex w-full flex-col items-center"
              >
                <ArchitectureNodeCard
                  node={node}
                  index={index}
                  selected={selectedNodeId === node.id}
                  configured={Boolean(configurations[node.id])}
                  onClick={() => setSelectedNodeId(node.id)}
                />

                {index < nodes.length - 1 && (
                  <div className="flex h-12 items-center justify-center text-slate-400">
                    <ArrowDown size={20} />
                  </div>
                )}
              </div>
            ))}
          </div>
        )}

        <div className="mt-6 border-t border-slate-200 pt-4 text-xs text-slate-500">
          {nodes.length} components · {Math.max(nodes.length - 1, 0)} connections
        </div>
      </section>

      <ArchitectureDetailsPanel
        projectId={projectId}
        node={selectedNode}
        configuration={
          selectedNode
            ? configurations[selectedNode.id]
            : undefined
        }
      />
    </div>
  );
}
