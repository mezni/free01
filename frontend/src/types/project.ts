export type ArchitectureType = "RAG" | "Agentic";

export type ProjectStatus =
  | "Draft"
  | "In Progress"
  | "Ready";

export type ConfigurationValue = string | number | boolean;

export type StepConfiguration = Record<string, ConfigurationValue>;

export interface Project {
  id: string;
  name: string;
  description: string;
  architectureType: ArchitectureType;
  status: ProjectStatus;
  specificationVersion: string;
  updatedAt: string;
  selectedSteps: string[];
  stepConfigurations: Record<string, StepConfiguration>;
}
