import { Outlet } from "react-router-dom";

import Sidebar from "@/widgets/sidebar";
import Header from "@/widgets/header";

function AppLayout() {
  return (
    <div className="flex min-h-screen bg-background text-foreground">
      <Sidebar />

      <div className="flex min-w-0 flex-1 flex-col">
        <Header />

        <main className="min-h-0 flex-1 overflow-y-auto bg-surface p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}

export default AppLayout;
