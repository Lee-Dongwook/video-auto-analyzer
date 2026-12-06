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
    <header className="flex h-16 shrink-0 items-center justify-between border-b border-border bg-white px-6">
      <h1 className="text-sm font-semibold text-foreground">{title}</h1>

      <div className="flex items-center gap-3">
        <span className="text-xs text-muted-foreground">Local Environment</span>

        <div className="flex size-8 items-center justify-center rounded-full bg-surface text-xs font-semibold text-foreground">
          DW
        </div>
      </div>
    </header>
  );
}

export default Header;
