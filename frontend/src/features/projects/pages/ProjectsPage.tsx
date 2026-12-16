import { Plus, FolderKanban } from "lucide-react";
import { useNavigate } from "react-router-dom";
import { useProjects } from "../context/ProjectsContext";

export function ProjectsPage() {
  const navigate = useNavigate();
  const { projects } = useProjects();

  return (
    <div className="mx-auto max-w-7xl space-y-6">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-semibold text-slate-900">
            Projects
          </h1>
          <p className="mt-2 text-sm text-slate-500">
            Manage your RAG and Agentic AI architecture projects.
          </p>
        </div>

        <button
          onClick={() => navigate("/projects/new")}
          className="inline-flex items-center justify-center gap-2 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-blue-700"
        >
          <Plus size={18} />
          Create Project
        </button>
      </div>

      {projects.length === 0 ? (
        <div className="rounded-xl border border-dashed border-slate-300 bg-white px-6 py-16 text-center">
          <FolderKanban className="mx-auto text-slate-400" size={32} />

          <h2 className="mt-4 font-semibold text-slate-900">
            No projects yet
          </h2>

          <p className="mt-2 text-sm text-slate-500">
            Create your first AI architecture project.
          </p>
        </div>
      ) : (
        <div className="overflow-hidden rounded-xl border border-slate-200 bg-white">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-slate-50 text-xs uppercase text-slate-500">
                <tr>
                  <th className="px-5 py-3 font-medium">Project</th>
                  <th className="px-5 py-3 font-medium">Type</th>
                  <th className="px-5 py-3 font-medium">Status</th>
                  <th className="px-5 py-3 font-medium">Version</th>
                  <th className="px-5 py-3 font-medium">Updated</th>
                </tr>
              </thead>

              <tbody className="divide-y divide-slate-100">
                {projects.map((project) => (
                  <tr
                    key={project.id}
                    onClick={() => navigate(`/projects/${project.id}/overview`)}
                    className="cursor-pointer hover:bg-slate-50"
                  >
                    <td className="min-w-64 px-5 py-4">
                      <p className="font-medium text-slate-900">
                        {project.name}
                      </p>
                      <p className="mt-1 text-xs text-slate-500">
                        {project.description || "No description"}
                      </p>
                    </td>

                    <td className="px-5 py-4">
                      <span
                        className={`rounded-md px-2 py-1 text-xs font-medium ${
                          project.architectureType === "RAG"
                            ? "bg-violet-50 text-violet-700"
                            : "bg-blue-50 text-blue-700"
                        }`}
                      >
                        {project.architectureType}
                      </span>
                    </td>

                    <td className="px-5 py-4 text-slate-600">
                      {project.status}
                    </td>

                    <td className="px-5 py-4 font-mono text-xs text-slate-600">
                      {project.specificationVersion}
                    </td>

                    <td className="whitespace-nowrap px-5 py-4 text-xs text-slate-500">
                      {project.updatedAt}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
