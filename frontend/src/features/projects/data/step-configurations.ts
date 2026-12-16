import type { ConfigurationValue } from "../../../types/project";

export type ConfigurationField = {
  name: string;
  label: string;
  type: "text" | "number" | "select" | "textarea" | "checkbox";
  description?: string;
  placeholder?: string;
  options?: { label: string; value: string }[];
  defaultValue: ConfigurationValue;
  min?: number;
  max?: number;
};

export type StepConfigurationSchema = {
  title: string;
  description: string;
  fields: ConfigurationField[];
};

export type StepConfiguration = Record<string, ConfigurationValue>;

export const stepConfigurationSchemas: Record<
  string,
  StepConfigurationSchema
> = {
  "document-ingestion": {
    title: "Document Ingestion",
    description: "Configure how documents enter your RAG pipeline.",
    fields: [
      {
        name: "source",
        label: "Document source",
        type: "select",
        defaultValue: "file-upload",
        options: [
          { label: "File upload", value: "file-upload" },
          { label: "REST API", value: "rest-api" },
          { label: "Cloud storage", value: "cloud-storage" },
        ],
      },
      {
        name: "supportedFormats",
        label: "Supported formats",
        type: "text",
        placeholder: "PDF, DOCX, TXT",
        defaultValue: "PDF, DOCX, TXT",
      },
      {
        name: "batchSize",
        label: "Batch size",
        type: "number",
        defaultValue: 100,
        min: 1,
        max: 10000,
      },
    ],
  },

  "document-parsing": {
    title: "Document Parsing",
    description: "Configure document content extraction.",
    fields: [
      {
        name: "parser",
        label: "Parsing engine",
        type: "select",
        defaultValue: "unstructured",
        options: [
          { label: "Unstructured", value: "unstructured" },
          { label: "PyMuPDF", value: "pymupdf" },
          { label: "Apache Tika", value: "tika" },
        ],
      },
      {
        name: "extractTables",
        label: "Extract tables",
        type: "checkbox",
        defaultValue: true,
      },
      {
        name: "extractImages",
        label: "Extract images",
        type: "checkbox",
        defaultValue: false,
      },
    ],
  },

  chunking: {
    title: "Text Chunking",
    description: "Define how documents are divided into chunks.",
    fields: [
      {
        name: "strategy",
        label: "Chunking strategy",
        type: "select",
        defaultValue: "recursive",
        options: [
          { label: "Recursive character", value: "recursive" },
          { label: "Fixed size", value: "fixed" },
          { label: "Semantic", value: "semantic" },
        ],
      },
      {
        name: "chunkSize",
        label: "Chunk size",
        type: "number",
        defaultValue: 1000,
        min: 100,
        max: 10000,
      },
      {
        name: "chunkOverlap",
        label: "Chunk overlap",
        type: "number",
        defaultValue: 150,
        min: 0,
        max: 2000,
      },
    ],
  },

  embeddings: {
    title: "Embeddings",
    description: "Configure the embedding model.",
    fields: [
      {
        name: "provider",
        label: "Provider",
        type: "select",
        defaultValue: "openai",
        options: [
          { label: "OpenAI", value: "openai" },
          { label: "Azure OpenAI", value: "azure-openai" },
          { label: "Hugging Face", value: "hugging-face" },
        ],
      },
      {
        name: "model",
        label: "Embedding model",
        type: "text",
        defaultValue: "text-embedding-3-small",
      },
      {
        name: "dimensions",
        label: "Vector dimensions",
        type: "number",
        defaultValue: 1536,
        min: 1,
        max: 10000,
      },
    ],
  },

  "vector-storage": {
    title: "Vector Storage",
    description: "Configure the vector database.",
    fields: [
      {
        name: "provider",
        label: "Vector database",
        type: "select",
        defaultValue: "pgvector",
        options: [
          { label: "PostgreSQL / pgvector", value: "pgvector" },
          { label: "Qdrant", value: "qdrant" },
          { label: "Pinecone", value: "pinecone" },
        ],
      },
      {
        name: "collectionName",
        label: "Collection name",
        type: "text",
        defaultValue: "documents",
      },
    ],
  },

  retrieval: {
    title: "Retrieval",
    description: "Configure document retrieval behavior.",
    fields: [
      {
        name: "strategy",
        label: "Retrieval strategy",
        type: "select",
        defaultValue: "similarity",
        options: [
          { label: "Similarity search", value: "similarity" },
          { label: "MMR", value: "mmr" },
          { label: "Hybrid search", value: "hybrid" },
        ],
      },
      {
        name: "topK",
        label: "Number of results (Top K)",
        type: "number",
        defaultValue: 5,
        min: 1,
        max: 100,
      },
      {
        name: "scoreThreshold",
        label: "Minimum relevance score",
        type: "number",
        defaultValue: 0.7,
        min: 0,
        max: 1,
      },
    ],
  },

  reranking: {
    title: "Reranking",
    description: "Configure the reranking model.",
    fields: [
      {
        name: "enabled",
        label: "Enable reranking",
        type: "checkbox",
        defaultValue: true,
      },
      {
        name: "provider",
        label: "Reranking provider",
        type: "select",
        defaultValue: "cohere",
        options: [
          { label: "Cohere", value: "cohere" },
          { label: "Cross-Encoder", value: "cross-encoder" },
        ],
      },
      {
        name: "topN",
        label: "Number of results after reranking",
        type: "number",
        defaultValue: 3,
        min: 1,
        max: 100,
      },
    ],
  },

  "response-generation": {
    title: "Response Generation",
    description: "Configure the LLM response generation.",
    fields: [
      {
        name: "provider",
        label: "LLM provider",
        type: "select",
        defaultValue: "openai",
        options: [
          { label: "OpenAI", value: "openai" },
          { label: "Azure OpenAI", value: "azure-openai" },
          { label: "Anthropic", value: "anthropic" },
        ],
      },
      {
        name: "model",
        label: "Model",
        type: "text",
        defaultValue: "gpt-4.1-mini",
      },
      {
        name: "temperature",
        label: "Temperature",
        type: "number",
        defaultValue: 0.2,
        min: 0,
        max: 2,
      },
      {
        name: "systemPrompt",
        label: "System prompt",
        type: "textarea",
        defaultValue: "Answer using the provided context. If the answer is not available, say so.",
      },
    ],
  },

  "agent-definition": {
    title: "Agent Definition",
    description: "Define the agent's identity and responsibilities.",
    fields: [
      {
        name: "name",
        label: "Agent name",
        type: "text",
        defaultValue: "Assistant Agent",
      },
      {
        name: "role",
        label: "Agent role",
        type: "textarea",
        defaultValue: "An AI agent responsible for completing assigned tasks.",
      },
    ],
  },

  "model-configuration": {
    title: "Model Configuration",
    description: "Configure the model used by the agent.",
    fields: [
      {
        name: "provider",
        label: "Provider",
        type: "select",
        defaultValue: "openai",
        options: [
          { label: "OpenAI", value: "openai" },
          { label: "Azure OpenAI", value: "azure-openai" },
          { label: "Anthropic", value: "anthropic" },
        ],
      },
      {
        name: "model",
        label: "Model",
        type: "text",
        defaultValue: "gpt-4.1-mini",
      },
      {
        name: "temperature",
        label: "Temperature",
        type: "number",
        defaultValue: 0.2,
        min: 0,
        max: 2,
      },
    ],
  },

  tools: {
    title: "Agent Tools",
    description: "Define the tools available to the agent.",
    fields: [
      {
        name: "enabledTools",
        label: "Enabled tools",
        type: "textarea",
        defaultValue: "web-search, calculator",
        description: "Enter tool identifiers separated by commas.",
      },
    ],
  },

  planning: {
    title: "Planning",
    description: "Configure the agent's planning behavior.",
    fields: [
      {
        name: "strategy",
        label: "Planning strategy",
        type: "select",
        defaultValue: "react",
        options: [
          { label: "ReAct", value: "react" },
          { label: "Plan and Execute", value: "plan-execute" },
        ],
      },
      {
        name: "maxIterations",
        label: "Maximum iterations",
        type: "number",
        defaultValue: 5,
        min: 1,
        max: 50,
      },
    ],
  },

  memory: {
    title: "Memory",
    description: "Configure agent memory.",
    fields: [
      {
        name: "type",
        label: "Memory type",
        type: "select",
        defaultValue: "conversation",
        options: [
          { label: "Conversation memory", value: "conversation" },
          { label: "Persistent memory", value: "persistent" },
          { label: "No memory", value: "none" },
        ],
      },
    ],
  },

  execution: {
    title: "Execution",
    description: "Configure the agent execution loop.",
    fields: [
      {
        name: "maxSteps",
        label: "Maximum execution steps",
        type: "number",
        defaultValue: 10,
        min: 1,
        max: 100,
      },
      {
        name: "timeoutSeconds",
        label: "Execution timeout (seconds)",
        type: "number",
        defaultValue: 120,
        min: 1,
        max: 3600,
      },
    ],
  },

  guardrails: {
    title: "Guardrails",
    description: "Define basic agent execution safeguards.",
    fields: [
      {
        name: "requireToolConfirmation",
        label: "Require confirmation before tool execution",
        type: "checkbox",
        defaultValue: true,
      },
      {
        name: "allowExternalActions",
        label: "Allow external actions",
        type: "checkbox",
        defaultValue: false,
      },
    ],
  },

  "human-approval": {
    title: "Human Approval",
    description: "Configure human approval requirements.",
    fields: [
      {
        name: "enabled",
        label: "Require human approval",
        type: "checkbox",
        defaultValue: true,
      },
      {
        name: "approvalDescription",
        label: "Approval instructions",
        type: "textarea",
        defaultValue: "Review the proposed action before execution.",
      },
    ],
  },

  evaluation: {
    title: "Evaluation",
    description: "Configure evaluation settings.",
    fields: [
      {
        name: "enabled",
        label: "Enable evaluation",
        type: "checkbox",
        defaultValue: true,
      },
      {
        name: "evaluationFrequency",
        label: "Evaluation frequency",
        type: "select",
        defaultValue: "on-demand",
        options: [
          { label: "On demand", value: "on-demand" },
          { label: "Every execution", value: "every-execution" },
        ],
      },
    ],
  },
};