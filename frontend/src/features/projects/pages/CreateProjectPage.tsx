import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import {
  ArrowLeft,
  Bot,
  Database,
  FolderPlus,
} from "lucide-react";
import { useProjects } from "../context/ProjectsContext";
import type { ArchitectureType } from "../../../types/project";

export function CreateProjectPage() {
  const navigate = useNavigate();
  const { createProject } = useProjects();

  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [architectureType, setArchitectureType] =
    useState<ArchitectureType | "">("");
  const [error, setError] = useState("");

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!name.trim()) {
      setError("Please enter a project name.");
      return;
    }

    if (!architectureType) {
      setError("Please select an architecture type.");
      return;
    }

    const project = createProject({
      name,
      description,
      architectureType,
    });

    navigate("/projects", {
      state: { createdProjectId: project.id },
    });
  }

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <button
        type="button"
        onClick={() => navigate(-1)}
        className="inline-flex items-center gap-2 text-sm text-slate-500 hover:text-slate-900"
      >
        <ArrowLeft size={16} />
        Back
      </button>

      <div>
        <div className="flex items-center gap-2 text-blue-600">
          <FolderPlus size={20} />
          <span className="text-sm font-medium">
            New AI Architecture Project
          </span>
        </div>

        <h1 className="mt-3 text-2xl font-semibold text-slate-900">
          Create your project
        </h1>

        <p className="mt-2 text-sm leading-6 text-slate-500">
          Define your project and choose the type of AI architecture
          you want to build.
        </p>
      </div>

      <form
        onSubmit={handleSubmit}
        className="space-y-6 rounded-xl border border-slate-200 bg-white p-5 shadow-sm sm:p-7"
      >
        <section className="space-y-4">
          <div>
            <label
              htmlFor="project-name"
              className="mb-2 block text-sm font-medium text-slate-700"
            >
              Project name <span className="text-red-500">*</span>
            </label>

            <input
              id="project-name"
              value={name}
              onChange={(event) => {
                setName(event.target.value);
                setError("");
              }}
              placeholder="e.g. Enterprise Knowledge Assistant"
              maxLength={100}
              required
              className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm outline-none transition focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
            />

            <p className="mt-1 text-xs text-slate-400">
              Give your project a clear, descriptive name.
            </p>
          </div>

          <div>
            <label
              htmlFor="project-description"
              className="mb-2 block text-sm font-medium text-slate-700"
            >
              Description
            </label>

            <textarea
              id="project-description"
              value={description}
              onChange={(event) => setDescription(event.target.value)}
              placeholder="Describe what you want your AI system to accomplish..."
              rows={4}
              maxLength={1000}
              className="w-full resize-y rounded-lg border border-slate-300 px-3 py-2.5 text-sm outline-none transition focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
            />

            <p className="mt-1 text-xs text-slate-400">
              Briefly explain the business problem or use case.
            </p>
          </div>
        </section>

        <div className="border-t border-slate-100" />

        <section>
          <div className="mb-4">
            <h2 className="text-base font-semibold text-slate-900">
              Choose architecture type
              <span className="ml-1 text-red-500">*</span>
            </h2>

            <p className="mt-1 text-sm text-slate-500">
              Select the architecture that best fits your project.
            </p>
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <button
              type="button"
              onClick={() => {
                setArchitectureType("RAG");
                setError("");
              }}
              aria-pressed={architectureType === "RAG"}
              className={`rounded-xl border p-5 text-left transition ${
                architectureType === "RAG"
                  ? "border-violet-500 bg-violet-50 ring-2 ring-violet-100"
                  : "border-slate-200 hover:border-violet-300 hover:bg-slate-50"
              }`}
            >
              <div className="flex items-center justify-between">
                <div className="rounded-lg bg-violet-100 p-3 text-violet-700">
                  <Database size={23} />
                </div>

                {architectureType === "RAG" && (
                  <span className="text-xs font-semibold text-violet-700">
                    Selected
                  </span>
                )}
              </div>

              <h3 className="mt-4 font-semibold text-slate-900">
                RAG Architecture
              </h3>

              <p className="mt-2 text-sm leading-5 text-slate-500">
                Build applications that retrieve information from
                your knowledge sources before generating answers.
              </p>

              <p className="mt-4 text-xs font-medium text-violet-700">
                Retrieval · Embeddings · Vector Storage
              </p>
            </button>

            <button
              type="button"
              onClick={() => {
                setArchitectureType("Agentic");
                setError("");
              }}
              aria-pressed={architectureType === "Agentic"}
              className={`rounded-xl border p-5 text-left transition ${
                architectureType === "Agentic"
                  ? "border-blue-500 bg-blue-50 ring-2 ring-blue-100"
                  : "border-slate-200 hover:border-blue-300 hover:bg-slate-50"
              }`}
            >
              <div className="flex items-center justify-between">
                <div className="rounded-lg bg-blue-100 p-3 text-blue-700">
                  <Bot size={23} />
                </div>

                {architectureType === "Agentic" && (
                  <span className="text-xs font-semibold text-blue-700">
                    Selected
                  </span>
                )}
              </div>

              <h3 className="mt-4 font-semibold text-slate-900">
                Agentic Architecture
              </h3>

              <p className="mt-2 text-sm leading-5 text-slate-500">
                Build AI agents that reason, use tools, execute tasks
                and interact with external systems.
              </p>

              <p className="mt-4 text-xs font-medium text-blue-700">
                Agents · Tools · Memory · Execution
              </p>
            </button>
          </div>
        </section>

        {error && (
          <p role="alert" className="text-sm font-medium text-red-600">
            {error}
          </p>
        )}

        <div className="flex flex-col-reverse justify-end gap-3 border-t border-slate-100 pt-5 sm:flex-row">
          <button
            type="button"
            onClick={() => navigate("/projects")}
            className="rounded-lg border border-slate-300 px-4 py-2.5 text-sm font-medium text-slate-700 hover:bg-slate-50"
          >
            Cancel
          </button>

          <button
            type="submit"
            className="inline-flex items-center justify-center gap-2 rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-medium text-white transition hover:bg-blue-700"
          >
            <FolderPlus size={17} />
            Create Project
          </button>
        </div>
      </form>
    </div>
  );
}
