import { ArrowRight, Plus } from "lucide-react";
import { useNavigate } from "react-router-dom";

export function WelcomeSection() {
  const navigate = useNavigate();

  return (
    <section className="flex flex-col justify-between gap-5 sm:flex-row sm:items-center">
      <div>
        <p className="text-sm font-medium text-blue-600">
          AI Architecture Studio
        </p>

        <h1 className="mt-2 text-2xl font-semibold tracking-tight text-slate-900 sm:text-3xl">
          Welcome to Arch-Forge
        </h1>

        <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-500">
          Design your RAG and Agentic AI systems, configure their
          architecture, and generate versioned codebases.
        </p>
      </div>

      <button
        onClick={() => navigate("/projects/new")}
        className="inline-flex shrink-0 items-center justify-center gap-2 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-medium text-white shadow-sm transition hover:bg-blue-700"
      >
        <Plus size={18} />
        Create Project
        <ArrowRight size={16} />
      </button>
    </section>
  );
}
