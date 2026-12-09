import { Link, useRouterState } from "@tanstack/react-router";
import type { ReactNode } from "react";
import { Home, Leaf, Vote, CreditCard, Wifi, BatteryFull } from "lucide-react";

const TABS = [
  { to: "/", label: "Home", icon: Home, exact: true },
  { to: "/living", label: "Living", icon: Leaf, exact: false },
  { to: "/improve", label: "Improve", icon: Vote, exact: false },
  { to: "/plans", label: "Plans", icon: CreditCard, exact: false },
] as const;

export function MobileShell({ children }: { children: ReactNode }) {
  const pathname = useRouterState({ select: (s) => s.location.pathname });

  return (
    <div className="min-h-[calc(100vh-57px)] bg-background sm:py-6 sm:px-4">
      <div className="mx-auto flex min-h-[calc(100vh-57px)] w-full max-w-[430px] flex-col bg-background sm:min-h-[780px] sm:overflow-hidden sm:rounded-[2.25rem] sm:border sm:border-slate-300/80 sm:shadow-xl">
        {/* Compact mobile status bar shown on desktop preview */}
        <div className="hidden items-center justify-between border-b bg-card px-6 py-2 font-mono text-[11px] font-medium text-muted-foreground sm:flex">
          <span>09:41</span>
          <span className="h-4 w-20 rounded-full bg-slate-900/90" aria-hidden="true" />
          <span className="flex items-center gap-1.5">
            <Wifi className="size-3.5" />
            <BatteryFull className="size-4" />
          </span>
        </div>

        {/* Scrollable resident app viewport */}
        <div className="flex-1 overflow-y-auto px-4 pt-4 pb-24 sm:pb-6">{children}</div>

        {/* Mobile bottom tab navigation */}
        <nav
          aria-label="Resident app navigation"
          className="fixed inset-x-0 bottom-0 z-20 border-t bg-card/95 backdrop-blur sm:sticky sm:inset-x-auto"
        >
          <div className="mx-auto grid max-w-[430px] grid-cols-4 px-2 py-2">
            {TABS.map(({ to, label, icon: Icon, exact }) => {
              const active = exact ? pathname === to : pathname.startsWith(to);
              return (
                <Link
                  key={to}
                  to={to}
                  className={`flex flex-col items-center gap-1 rounded-xl py-1.5 text-[11px] font-semibold transition-colors ${
                    active
                      ? "bg-primary/10 text-primary"
                      : "text-muted-foreground hover:text-foreground"
                  }`}
                >
                  <Icon className="size-5" />
                  <span>{label}</span>
                </Link>
              );
            })}
          </div>
        </nav>
      </div>
    </div>
  );
}
