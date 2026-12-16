import {
  ragSteps,
  agenticSteps,
} from "./architecture-steps";

export interface ArchitectureNode {
  id: string;
  title: string;
  description: string;
  category: string;
}

export interface ArchitectureEdge {
  source: string;
  target: string;
}

export function buildArchitectureFlow(
  architectureType: "RAG" | "Agentic",
  selectedSteps: string[],
): ArchitectureNode[] {
  const catalog =
    architectureType === "RAG" ? ragSteps : agenticSteps;

  return selectedSteps
    .map((id) => {
      const step = catalog.find((item) => item.id === id);

      if (!step) return null;

      return {
        id: step.id,
        title: step.name,
        description: step.description,
        category:
          architectureType === "RAG"
            ? "RAG component"
            : "Agent component",
      };
    })
    .filter((node): node is ArchitectureNode => node !== null);
}

export function buildArchitectureEdges(
  nodes: ArchitectureNode[],
): ArchitectureEdge[] {
  return nodes.slice(0, -1).map((node, index) => ({
    source: node.id,
    target: nodes[index + 1].id,
  }));
}
