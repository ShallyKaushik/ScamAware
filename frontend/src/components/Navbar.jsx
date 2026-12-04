import { Shield } from "lucide-react";

export default function Navbar() {
  return (
    <header className="border-b border-slate-200 bg-white">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3.5 sm:px-6 lg:px-8">
        <a
          href="#top"
          className="flex items-center gap-2.5 text-slate-900 focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-700"
        >
          <span className="flex h-8 w-8 items-center justify-center rounded-md bg-[#0f2942] text-white">
            <Shield className="h-4 w-4" aria-hidden="true" />
          </span>
          <span className="text-base font-bold tracking-tight text-slate-900 sm:text-lg">
            ScamAware
          </span>
        </a>

        <nav
          aria-label="Primary navigation"
          className="flex items-center gap-6 text-sm font-medium text-slate-600"
        >
          <a
            href="#submit-section"
            className="transition-colors hover:text-slate-900"
          >
            Analyze
          </a>
          <a
            href="#awareness-section"
            className="transition-colors hover:text-slate-900"
          >
            Awareness Studio
          </a>
        </nav>
      </div>
    </header>
  );
}
