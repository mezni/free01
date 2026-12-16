export interface ArchitectureStepOption {
  id: string;
  name: string;
  description: string;
  recommended?: boolean;
}

export const ragSteps: ArchitectureStepOption[] = [
  {
    id: "document-ingestion",
    name: "Document Ingestion",
    description: "Import documents from files, APIs, or external sources.",
    recommended: true,
  },
  {
    id: "document-parsing",
    name: "Document Parsing",
    description: "Extract text and structured content from documents.",
    recommended: true,
  },
  {
    id: "chunking",
    name: "Text Chunking",
    description: "Split documents into smaller pieces for processing.",
    recommended: true,
  },
  {
    id: "embeddings",
    name: "Embeddings",
    description: "Convert text chunks into vector representations.",
    recommended: true,
  },
  {
    id: "vector-storage",
    name: "Vector Storage",
    description: "Store and manage document embeddings.",
    recommended: true,
  },
  {
    id: "retrieval",
    name: "Retrieval",
    description: "Retrieve relevant document chunks for a user query.",
    recommended: true,
  },
  {
    id: "reranking",
    name: "Reranking",
    description: "Improve retrieval relevance by reranking results.",
  },
  {
    id: "response-generation",
    name: "Response Generation",
    description: "Generate answers using retrieved context and an LLM.",
    recommended: true,
  },
  {
    id: "evaluation",
    name: "Evaluation",
    description: "Evaluate retrieval quality and generated responses.",
  },
];

export const agenticSteps: ArchitectureStepOption[] = [
  {
    id: "agent-definition",
    name: "Agent Definition",
    description: "Define the agent's identity, role, and responsibilities.",
    recommended: true,
  },
  {
    id: "model-configuration",
    name: "Model Configuration",
    description: "Choose and configure the model used by the agent.",
    recommended: true,
  },
  {
    id: "tools",
    name: "Tools",
    description: "Define the tools and external services the agent can use.",
    recommended: true,
  },
  {
    id: "planning",
    name: "Planning",
    description: "Define how the agent plans and handles tasks.",
  },
  {
    id: "memory",
    name: "Memory",
    description: "Configure short-term or persistent agent memory.",
  },
  {
    id: "execution",
    name: "Execution",
    description: "Configure the agent execution loop.",
    recommended: true,
  },
  {
    id: "guardrails",
    name: "Guardrails",
    description: "Define safety policies and execution constraints.",
    recommended: true,
  },
  {
    id: "human-approval",
    name: "Human Approval",
    description: "Require human review before sensitive actions.",
  },
  {
    id: "evaluation",
    name: "Evaluation",
    description: "Evaluate agent behavior and task outcomes.",
  },
];