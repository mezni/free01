
import {
  Bot,
  ChevronLeft,
  FolderKanban,
  LayoutDashboard,
  Settings,
  X,
} from "lucide-react";
import { NavLink } from "react-router-dom";

interface AppSidebarProps {
  open: boolean;
  onClose: () => void;
}

const navigation = [
  {
    label: "Workspace",
    items: [
      { name: "Dashboard", path: "/", icon: LayoutDashboard },
      { name: "Projects", path: "/projects", icon: FolderKanban },
    ],
  },
  {
    label: "Preferences",
    items: [
      { name: "Settings", path: "/settings", icon: Settings },
    ],
  },
];

export function AppSidebar({ open, onClose }: AppSidebarProps) {
  return (
    <>
      {open && (
        <button
          aria-label="Close navigation"
          className="fixed inset-0 z-40 bg-black/50 lg:hidden"
          onClick={onClose}
        />
      )}

      <aside
        className={`fixed inset-y-0 left-0 z-50 flex w-64 flex-col
          border-r border-slate-800 bg-slate-950 text-slate-300
          transition-transform duration-200 lg:static lg:translate-x-0
          ${open ? "translate-x-0" : "-translate-x-full"}`}
      >
        <div className="flex h-16 items-center justify-between border-b border-slate-800 px-5">
          <div className="flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-blue-600 text-white">
              <Bot size={21} />
            </div>
            <div>
              <h1 className="text-lg font-semibold tracking-tight text-white">
                Arch-Forge
              </h1>
              <p className="text-xs text-slate-500">AI Architecture Studio</p>
            </div>
          </div>

          <button
            className="rounded-md p-1 text-slate-400 hover:bg-slate-800 lg:hidden"
            onClick={onClose}
            aria-label="Close sidebar"
          >
            <X size={19} />
          </button>
        </div>

        <nav className="flex-1 space-y-8 overflow-y-auto px-3 py-6">
          {navigation.map((group) => (
            <div key={group.label}>
              <p className="mb-3 px-3 text-xs font-semibold uppercase tracking-wider text-slate-500">
                {group.label}
              </p>

              <div className="space-y-1">
                {group.items.map((item) => {
                  const Icon = item.icon;

                  return (
                    <NavLink
                      key={item.path}
                      to={item.path}
                      end={item.path === "/"}
                      onClick={onClose}
                      className={({ isActive }) =>
                        `flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm transition-colors ${
                          isActive
                            ? "bg-blue-600/15 font-medium text-blue-400"
                            : "text-slate-400 hover:bg-slate-800 hover:text-white"
                        }`
                      }
                    >
                      <Icon size={18} />
                      {item.name}
                    </NavLink>
                  );
                })}
              </div>
            </div>
          ))}
        </nav>

        <div className="border-t border-slate-800 p-4">
          <div className="flex items-center gap-3 rounded-lg bg-slate-900 p-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-full bg-slate-700 text-sm font-semibold text-white">
              AF
            </div>
            <div className="min-w-0 flex-1">
              <p className="truncate text-sm font-medium text-white">
                Workspace
              </p>
              <p className="truncate text-xs text-slate-500">
                Free workspace
              </p>
            </div>
            <ChevronLeft size={16} className="rotate-180 text-slate-500" />
          </div>
        </div>
      </aside>
    </>
  );
}

