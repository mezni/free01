import { Navigate, useParams } from "react-router-dom";
import { useProjects } from "../context/ProjectsContext";
import { WorkspaceSidebar } from "../components/workspace/WorkspaceSidebar";
import { WorkspaceHeader } from "../components/workspace/WorkspaceHeader";
import { WorkspaceOverview } from "../components/workspace/WorkspaceOverview";
import SelectArchitectureStepsPage from "./SelectArchitectureStepsPage";
import ProjectConfigurationPage from "./ProjectConfigurationPage";
import ArchitectureOverviewPage from "./ArchitectureOverviewPage";

const stepTitles: Record<string, string> = {
  steps: "Select Architecture Steps",
  configuration: "Configuration",
  architecture: "Architecture Overview",
  validation: "Validation",
  generation: "Code Generation",
};

export function ProjectWorkspacePage() {
  const { projectId, stepId = "overview" } = useParams();
  const { projects } = useProjects();

  const project = projects.find((item) => item.id === projectId);

  if (!project) {
    return <Navigate to="/projects" replace />;
  }

  const validSteps = [
    "overview",
    "steps",
    "configuration",
    "architecture",
    "validation",
    "generation",
  ];

  const implementedSteps = [
    "overview",
    "steps",
    "configuration",
    "architecture",
  ];

  if (!validSteps.includes(stepId)) {
    return <Navigate to={"/projects/" + project.id + "/overview"} replace />;
  }

  // Compute whether to show the generic placeholder content
  // (only show when step is NOT in implementedSteps)
  const isStepImplemented = implementedSteps.includes(stepId);
  const showPlaceholder = !isStepImplemented;

  return (
    <div className="flex min-h-screen flex-col bg-slate-50 lg:flex-row">
      <WorkspaceSidebar
        projectId={project.id}
        projectName={project.name}
        architectureType={project.architectureType}
      />

      <div className="flex min-w-0 flex-1 flex-col">
        <WorkspaceHeader
          projectName={project.name}
          architectureType={project.architectureType}
          specificationVersion={project.specificationVersion}
        />

        <main className="flex-1 p-4 sm:p-6 lg:p-8">
          {stepId === "overview" ? (
            <WorkspaceOverview project={project} />
          ) : (
            stepId === "steps" ? (
              <SelectArchitectureStepsPage
                key={project.id}
                project={project}
              />
            ) : (
              stepId === "configuration" ? (
                <ProjectConfigurationPage
                  key={project.id}
                  project={project}
                />
              ) : (
                stepId === "architecture" ? (
                  <ArchitectureOverviewPage
                    key={project.id}
                    project={project}
                  />
                ) : (
                  showPlaceholder
                    ? (
                        <div className="mx-auto max-w-6xl">
                          <h1 className="text-2xl font-semibold text-slate-900">
                            {stepTitles[stepId]}
                          </h1>

                          <p className="mt-2 text-sm text-slate-500">
                            This workspace section will be implemented in the
                              next development steps.
                          </p>
                        </div>
                      )
                    : null
                )
              )
            )
          )}
        </main>
      </div>
    </div>
  );
}