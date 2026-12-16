import { createBrowserRouter } from "react-router-dom";
import { AppLayout } from "../components/layout/AppLayout";
import { DashboardPage } from "../features/dashboard/pages/DashboardPage";
import { ProjectsPage } from "../features/projects/pages/ProjectsPage";
import { CreateProjectPage } from "../features/projects/pages/CreateProjectPage";
import { SettingsPage } from "../features/settings/pages/SettingsPage";
import { ProjectWorkspacePage } from "../features/projects/pages/ProjectWorkspacePage";

export const router = createBrowserRouter([
  {
    element: <AppLayout />,
    children: [
      {
        path: "/",
        element: <DashboardPage />,
      },
      {
        path: "/projects",
        element: <ProjectsPage />,
      },
      {
        path: "/projects/new",
        element: <CreateProjectPage />,
      },
      {
        path: "/projects/:projectId/:stepId?",
        element: <ProjectWorkspacePage />,
      },
      {
        path: "/settings",
        element: <SettingsPage />,
      },
    ],
  },
]);
