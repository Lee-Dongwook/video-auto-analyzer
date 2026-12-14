import { NavLink } from "react-router-dom";
import { useTranslation } from "react-i18next";

const navigationItems = [
  {
    key: "dashboard",
    path: "/app",
    end: true,
  },
  {
    key: "projects",
    path: "/app/projects",
  },
  {
    key: "settings",
    path: "/app/settings",
  },
  {
    key: "developer",
    path: "/app/developer",
  },
] as const;

function Sidebar() {
  const { t } = useTranslation();

  return (
    <aside className="flex w-64 shrink-0 flex-col border-r border-border bg-white">
      <div className="flex h-16 items-center border-b border-border px-6">
        <span className="text-lg font-bold tracking-tight text-foreground">
          FRAME<span className="text-indigo-600">.</span>
        </span>
      </div>

      <nav className="flex-1 space-y-1 p-4">
        <p className="mb-3 px-3 text-xs font-semibold uppercase tracking-wider text-muted-foreground">
          {t("app.workspace")}
        </p>

        {navigationItems.map((item) => (
          <NavLink
            key={item.path}
            to={item.path}
            end={"end" in item ? item.end : false}
            className={({ isActive }) =>
              [
                "flex items-center rounded-lg px-3 py-2.5 text-sm font-medium transition-colors",
                isActive
                  ? "bg-blue-50 text-blue-700"
                  : "text-gray-600 hover:bg-surface hover:text-foreground",
              ].join(" ")
            }
          >
            {t(`app.navigation.${item.key}`)}
          </NavLink>
        ))}
      </nav>

      <div className="border-t border-border p-4">
        <p className="text-xs font-semibold text-muted-foreground">FRAME.</p>
        <p className="mt-1 text-xs text-gray-400">{t("app.environment")}</p>
      </div>
    </aside>
  );
}

export default Sidebar;
