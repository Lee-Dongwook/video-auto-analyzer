import { createBrowserRouter, Navigate } from "react-router-dom";

import DashboardPage from "@/pages/dashboard";
import ProjectsPage from "@/pages/projects";
import WorkspacePage from "@/pages/workspace";
import SettingsPage from "@/pages/settings";
import AppLayout from "@/widgets/app-layout";

export const router = createBrowserRouter([
  {
    path: "/",
    element: <AppLayout />,
    children: [
      {
        index: true,
        element: <DashboardPage />,
      },
      {
        path: "projects",
        element: <ProjectsPage />,
      },
      {
        path: "workspace/:videoId",
        element: <WorkspacePage />,
      },
      {
        path: "settings",
        element: <SettingsPage />,
      },
    ],
  },
  {
    path: "*",
    element: <Navigate to="/" replace />,
  },
]);
