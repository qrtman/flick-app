import { Link } from "@tanstack/react-router";

export function SiteHeader() {
  const baseClass =
    "px-3 py-2 rounded-full text-sm font-medium text-muted-foreground hover:text-foreground transition-colors";
  const activeProps = {
    className: "px-3 py-2 rounded-full text-sm font-medium bg-primary text-primary-foreground",
  };

  return (
    <header className="sticky top-0 z-20 border-b bg-background/85 backdrop-blur">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-5 py-2">
        <Link to="/" className="flex items-center">
          <img src="/flick-logo.png" alt="Flick" className="h-9 w-auto rounded-lg" />
        </Link>
        <nav className="flex gap-1">
          <Link to="/" className={baseClass} activeOptions={{ exact: true }} activeProps={activeProps}>
            Home
          </Link>
          <Link to="/improve" className={baseClass} activeProps={activeProps}>
            Improve
          </Link>
          <Link to="/living" className={baseClass} activeProps={activeProps}>
            Living
          </Link>
          <Link to="/flowers" className={baseClass} activeProps={activeProps}>
            Flowers
          </Link>
        </nav>
      </div>
    </header>
  );
}
