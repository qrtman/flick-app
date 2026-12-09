import { Link, useRouterState } from "@tanstack/react-router";
import { Smartphone, LayoutDashboard, Box } from "lucide-react";

export function SiteHeader() {
  const pathname = useRouterState({ select: (s) => s.location.pathname });
  const isManager = pathname.startsWith("/manager");
  const is3D = pathname.startsWith("/model3d");
  const isResident = !isManager && !is3D;

  return (
    <header className="sticky top-0 z-30 border-b bg-card/90 backdrop-blur">
      <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-2 px-4 py-2.5">
        <Link to="/" className="flex items-center gap-2.5">
          <img src="/flick-logo.png" alt="Flick" className="h-8 w-auto rounded-lg" />
          <span className="hidden rounded-md border bg-secondary/70 px-2 py-0.5 font-mono text-[11px] font-medium text-secondary-foreground sm:inline-block">
            Barcelona Pilot · 120 Units
          </span>
        </Link>

        <nav
          aria-label="Platform view switcher"
          className="flex items-center gap-1 rounded-xl border bg-background p-1"
        >
          <Link
            to="/"
            className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-semibold transition-colors sm:text-sm ${
              isResident
                ? "bg-primary text-primary-foreground shadow-xs"
                : "text-muted-foreground hover:text-foreground"
            }`}
          >
            <Smartphone className="size-3.5" />
            <span>Resident App</span>
          </Link>
          <Link
            to="/manager"
            className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-semibold transition-colors sm:text-sm ${
              isManager
                ? "bg-slate-900 text-white shadow-xs"
                : "text-muted-foreground hover:text-foreground"
            }`}
          >
            <LayoutDashboard className="size-3.5" />
            <span>Manager Console</span>
          </Link>
          <Link
            to="/model3d"
            className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-semibold transition-colors sm:text-sm ${
              is3D
                ? "bg-primary text-primary-foreground shadow-xs"
                : "text-muted-foreground hover:text-foreground"
            }`}
          >
            <Box className="size-3.5" />
            <span>3D Hardware</span>
          </Link>
        </nav>
      </div>
    </header>
  );
}
