import { ShieldCheck } from "lucide-react";

export default function Navbar({ backendOnline }) {
  return (
    <header className="sticky top-0 z-30 border-b border-slate-200 bg-white/95 backdrop-blur">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3.5 sm:px-6 lg:px-8">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-600 text-white shadow-sm">
            <ShieldCheck className="h-5 w-5" aria-hidden="true" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <span className="text-lg font-bold tracking-tight text-slate-900">
                ScamAware
              </span>
              <span className="rounded-full bg-indigo-50 px-2.5 py-0.5 text-xs font-semibold text-indigo-700 ring-1 ring-inset ring-indigo-200">
                by EnfoldAI
              </span>
            </div>
            <p className="hidden text-xs text-slate-500 sm:block">
              AI Scam Analysis &amp; Multilingual Awareness Studio
            </p>
          </div>
        </div>

        <div className="flex items-center gap-3">
          <div
            className="flex items-center gap-2 rounded-full border border-slate-200 bg-slate-50 px-3 py-1 text-xs font-medium text-slate-700"
            title="FastAPI backend connection status"
          >
            <span
              className={`h-2 w-2 rounded-full ${
                backendOnline === null
                  ? "bg-slate-400"
                  : backendOnline
                    ? "bg-emerald-500"
                    : "bg-rose-500"
              }`}
              aria-hidden="true"
            />
            <span>
              {backendOnline === null
                ? "Checking API..."
                : backendOnline
                  ? "API Connected"
                  : "API Offline"}
            </span>
          </div>
        </div>
      </div>
    </header>
  );
}
