import { createBrowserRouter, Navigate } from "react-router-dom";

import LandingPage from "@/pages/landing";
import DashboardPage from "@/pages/dashboard";
import ProjectsPage from "@/pages/projects";
import WorkspacePage from "@/pages/workspace";
import SettingsPage from "@/pages/settings";
import DeveloperPage from "@/pages/developer";
import AppLayout from "@/widgets/app-layout";

export const router = createBrowserRouter([
  {
    path: "/",
    element: <LandingPage />,
  },
  {
    path: "/app",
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
      {
        path: "developer",
        element: <DeveloperPage />,
      },
    ],
  },
  {
    path: "*",
    element: <Navigate to="/" replace />,
  },
]);
