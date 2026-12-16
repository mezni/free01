import type { Project } from "../../../types/project";

interface Props {
  project: Project;
}

const architectureTypes = {
  RAG: "Retrieval-Augmented Generation",
  Agentic: "Agentic AI",
} as const;

const stepTitles: Record<string, string> = {
  "document-ingestion": "Document Ingestion",
  "document-parsing": "Document Parsing",
  chunking: "Text Chunking",
  embeddings: "Embeddings",
  "vector-storage": "Vector Storage",
  retrieval: "Retrieval",
  reranking: "Reranking",
  "response-generation": "Response Generation",
  "agent-definition": "Agent Definition",
  "model-configuration": "Model Configuration",
  tools: "Agent Tools",
  planning: "Planning",
  memory: "Memory",
  execution: "Execution",
  guardrails: "Guardrails",
  "human-approval": "Human Approval",
  evaluation: "Evaluation",
};

export default function ArchitectureOverviewPage({ project }: Props) {
  return (
    <div className="p-6">
      <h1 className="text-2xl font-semibold text-slate-900">
        {architectureTypes[project.architectureType]} Overview
      </h1>

      <div className="mt-4 rounded-xl border border-slate-200 bg-white p-5">
        <h2 className="text-lg font-medium text-slate-700">Project Details</h2>

        <div className="mt-3 grid grid-cols-2 gap-4">
          <div>
            <p className="text-sm text-slate-500">Project Name</p>
            <p className="font-medium text-slate-900">{project.name}</p>
          </div>
          <div>
            <p className="text-sm text-slate-500">Architecture Type</p>
            <p className="font-medium text-slate-900">
              {architectureTypes[project.architectureType]}
            </p>
          </div>
          <div>
            <p className="text-sm text-slate-500">Status</p>
            <p className="font-medium text-slate-900">{project.status}</p>
          </div>
          <div>
            <p className="text-sm text-slate-500">Version</p>
            <p className="font-medium text-slate-900">
              {project.specificationVersion}
            </p>
          </div>
        </div>

        <div className="mt-6 border-t border-slate-200 pt-4">
          <p className="text-sm text-slate-500">Selected Steps</p>
          <ul className="mt-1 space-y-1">
            {project.selectedSteps.length > 0 ? (
              project.selectedSteps.map((stepId) => (
                <li key={stepId} className="text-sm text-slate-600">
                  {stepTitles[stepId] || stepId}
                </li>
              ))
            ) : (
              <li className="text-sm text-slate-500">No steps selected</li>
            )}
          </ul>
        </div>
      </div>
    </div>
  );
}
