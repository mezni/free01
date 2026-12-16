import {
  createContext,
  useContext,
  useEffect,
  useState,
  type ReactNode,
} from "react";
import type { Project, ArchitectureType } from "../../../types/project";
import { mockProjects } from "../../dashboard/data/mock-projects";

interface CreateProjectInput {
  name: string;
  description: string;
  architectureType: ArchitectureType;
}

interface ProjectsContextValue {
  projects: Project[];
  createProject: (input: CreateProjectInput) => Project;
}

const STORAGE_KEY = "arch-forge-projects";

const ProjectsContext = createContext<ProjectsContextValue | undefined>(
  undefined,
);

function loadProjects(): Project[] {
  try {
    const storedProjects = localStorage.getItem(STORAGE_KEY);

    if (storedProjects) {
      const parsed: unknown = JSON.parse(storedProjects);

      if (Array.isArray(parsed)) {
        return parsed as Project[];
      }
    }
  } catch {
    console.error("Unable to load Arch-Forge projects from localStorage.");
  }

  return mockProjects;
}

interface ProjectsProviderProps {
  children: ReactNode;
}

export function ProjectsProvider({ children }: ProjectsProviderProps) {
  const [projects, setProjects] = useState<Project[]>(loadProjects);

  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(projects));
    } catch {
      console.error("Unable to save Arch-Forge projects to localStorage.");
    }
  }, [projects]);

  function createProject(input: CreateProjectInput): Project {
    const project: Project = {
      id: crypto.randomUUID(),
      name: input.name.trim(),
      description: input.description.trim(),
      architectureType: input.architectureType,
      status: "Draft",
      specificationVersion: "v1.0",
      updatedAt: new Date().toISOString().slice(0, 10),
    };

    setProjects((currentProjects) => [project, ...currentProjects]);

    return project;
  }

  return (
    <ProjectsContext.Provider value={{ projects, createProject }}>
      {children}
    </ProjectsContext.Provider>
  );
}

export function useProjects() {
  const context = useContext(ProjectsContext);

  if (!context) {
    throw new Error("useProjects must be used within ProjectsProvider.");
  }

  return context;
}
