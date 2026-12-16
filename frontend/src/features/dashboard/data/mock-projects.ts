import type { Project } from "../../../types/project";

export const mockProjects: Project[] = [
  {
    id: "1",
    name: "Enterprise Knowledge Assistant",
    description: "Internal document search and knowledge assistant.",
    architectureType: "RAG",
    status: "In Progress",
    specificationVersion: "v1.2",
    updatedAt: "2026-12-14",
    selectedSteps: [],
    stepConfigurations: {},
  },
  {
    id: "2",
    name: "Customer Support Agent",
    description: "An agent that handles customer support requests.",
    architectureType: "Agentic",
    status: "Draft",
    specificationVersion: "v1.0",
    updatedAt: "2026-12-13",
    selectedSteps: [],
    stepConfigurations: {},
  },
  {
    id: "3",
    name: "Technical Documentation Search",
    description: "Search and retrieve technical documentation.",
    architectureType: "RAG",
    status: "Ready",
    specificationVersion: "v2.1",
    updatedAt: "2026-12-10",
    selectedSteps: [],
    stepConfigurations: {},
  },
];
