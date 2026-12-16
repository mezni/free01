import {
  LayoutDashboard,
  ListChecks,
  SlidersHorizontal,
  Workflow,
  ShieldCheck,
  Code,
} from "lucide-react";

export const workspaceSteps = [
  {
    id: "overview",
    label: "Overview",
    description: "Project information",
    icon: LayoutDashboard,
  },
  {
    id: "steps",
    label: "Select Steps",
    description: "Choose architecture capabilities",
    icon: ListChecks,
  },
  {
    id: "configuration",
    label: "Configuration",
    description: "Configure selected components",
    icon: SlidersHorizontal,
  },
  {
    id: "architecture",
    label: "Architecture",
    description: "Review architecture design",
    icon: Workflow,
  },
  {
    id: "validation",
    label: "Validation",
    description: "Validate your specification",
    icon: ShieldCheck,
  },
  {
    id: "generation",
    label: "Code Generation",
    description: "Generate your codebase",
    icon: Code,
  },
] as const;
