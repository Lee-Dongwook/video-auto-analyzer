import { useLocation } from "react-router-dom";

const pageTitles: Record<string, string> = {
  "/": "Dashboard",
  "/projects": "Projects",
  "/settings": "Settings",
};

function Header() {
  const location = useLocation();

  const title =
    pageTitles[location.pathname] ??
    (location.pathname.startsWith("/workspace/")
      ? "Video Workspace"
      : "AI Video Platform");

  return (
    <header className="flex h-16 shrink-0 items-center justify-between border-b border-zinc-800 px-6">
      <h1 className="text-sm font-semibold text-zinc-100">{title}</h1>

      <div className="flex items-center gap-3">
        <span className="text-xs text-zinc-500">Local Environment</span>

        <div className="flex size-8 items-center justify-center rounded-full bg-zinc-800 text-xs font-semibold text-zinc-300">
          DW
        </div>
      </div>
    </header>
  );
}

export default Header;
