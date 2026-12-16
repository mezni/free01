export type ArchitectureType = "RAG" | "Agentic";

export type ProjectStatus =
  | "Draft"
  | "In Progress"
  | "Ready";

export interface Project {
  id: string;
  name: string;
  description: string;
  architectureType: ArchitectureType;
  status: ProjectStatus;
  specificationVersion: string;
  updatedAt: string;
  selectedSteps: string[];
}
