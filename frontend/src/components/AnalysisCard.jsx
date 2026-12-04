import {
  AlertTriangle,
  CheckCircle2,
  Lock,
  ShieldAlert,
  ShieldCheck,
} from "lucide-react";

const RISK_STYLES = {
  High: "border-red-200 bg-red-50 text-red-800",
  Medium: "border-amber-200 bg-amber-50 text-amber-800",
  Low: "border-emerald-200 bg-emerald-50 text-emerald-800",
};

export default function AnalysisCard({ analysis, isLoading }) {
  if (isLoading) {
    return (
      <section
        aria-label="Analysis loading"
        className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"
      >
        <div className="animate-pulse space-y-4">
          <div className="flex items-center justify-between">
            <div className="h-6 w-48 rounded bg-slate-200" />
            <div className="h-6 w-24 rounded-full bg-slate-200" />
          </div>
          <div className="h-4 w-full rounded bg-slate-100" />
          <div className="h-4 w-5/6 rounded bg-slate-100" />
          <div className="grid gap-3 pt-2 sm:grid-cols-2">
            <div className="h-24 rounded-xl bg-slate-100" />
            <div className="h-24 rounded-xl bg-slate-100" />
          </div>
        </div>
      </section>
    );
  }

  if (!analysis) {
    return (
      <section
        aria-label="Analysis results placeholder"
        className="rounded-2xl border border-dashed border-slate-300 bg-white/70 p-8 text-center"
      >
        <ShieldAlert
          className="mx-auto mb-3 h-9 w-9 text-slate-400"
          aria-hidden="true"
        />
        <h3 className="text-base font-semibold text-slate-800">
          No Analysis Yet
        </h3>
        <p className="mx-auto mt-1 max-w-md text-sm text-slate-500">
          Submit a suspicious message, screenshot, or article URL and click{" "}
          <span className="font-medium text-slate-700">Analyze</span> to inspect
          scam category, risk level, warning signs, and safe actions.
        </p>
      </section>
    );
  }

  const riskBadgeClass =
    RISK_STYLES[analysis.risk_level] ||
    "border-slate-200 bg-slate-100 text-slate-800";

  return (
    <section
      aria-label="Scam analysis results"
      className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-6"
    >
      {/* Header Row */}
      <div className="flex flex-wrap items-start justify-between gap-3 border-b border-slate-100 pb-4">
        <div>
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">
            Scam Category
          </span>
          <h3 className="mt-0.5 text-xl font-bold text-slate-900">
            {analysis.scam_category}
          </h3>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <span
            className={`inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-xs font-semibold ${riskBadgeClass}`}
          >
            <AlertTriangle className="h-3.5 w-3.5" aria-hidden="true" />
            {analysis.risk_level} Risk
          </span>
          <span className="rounded-full border border-slate-200 bg-slate-50 px-2.5 py-1 text-xs font-medium text-slate-600">
            {analysis.analysis_source === "gemini"
              ? "Gemini AI"
              : "Rule-Based Fallback"}
          </span>
        </div>
      </div>

      {/* Fallback Notice if applicable */}
      {analysis.analysis_source === "rule_based_fallback" &&
        analysis.fallback_reason && (
          <div className="mt-4 rounded-xl border border-amber-200 bg-amber-50 px-3.5 py-2.5 text-xs text-amber-900">
            <span className="font-semibold">Fallback active:</span>{" "}
            {analysis.fallback_reason}
          </div>
        )}

      {/* Privacy Masking Notice */}
      {analysis.privacy_masked && (
        <div className="mt-4 flex flex-wrap items-center gap-2 rounded-xl border border-indigo-100 bg-indigo-50/70 px-3.5 py-2 text-xs text-indigo-900">
          <Lock className="h-3.5 w-3.5 shrink-0 text-indigo-600" aria-hidden="true" />
          <span className="font-semibold">Privacy protection applied:</span>
          <span>
            Masked {analysis.masked_fields.join(", ").replaceAll("_", " ")} before
            analysis.
          </span>
        </div>
      )}

      {/* Explanation */}
      <p className="mt-4 text-sm leading-relaxed text-slate-700">
        {analysis.explanation}
      </p>

      {/* Warning Signs & Recommended Actions */}
      <div className="mt-5 grid gap-4 md:grid-cols-2">
        <div className="rounded-xl border border-slate-200 bg-slate-50/70 p-4">
          <h4 className="flex items-center gap-2 text-sm font-semibold text-slate-900">
            <AlertTriangle
              className="h-4 w-4 text-amber-600"
              aria-hidden="true"
            />
            Warning Signs
          </h4>
          {analysis.indicators?.length > 0 ? (
            <ul className="mt-2.5 space-y-2 text-sm text-slate-700">
              {analysis.indicators.map((item, index) => (
                <li key={index} className="flex items-start gap-2">
                  <span
                    className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-amber-600"
                    aria-hidden="true"
                  />
                  <span>{item}</span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="mt-2 text-sm text-slate-500">
              No strong warning signs detected.
            </p>
          )}
        </div>

        <div className="rounded-xl border border-emerald-200/80 bg-emerald-50/40 p-4">
          <h4 className="flex items-center gap-2 text-sm font-semibold text-slate-900">
            <ShieldCheck
              className="h-4 w-4 text-emerald-700"
              aria-hidden="true"
            />
            Recommended Safe Actions
          </h4>
          {analysis.recommended_actions?.length > 0 ? (
            <ul className="mt-2.5 space-y-2 text-sm text-slate-700">
              {analysis.recommended_actions.map((action, index) => (
                <li key={index} className="flex items-start gap-2">
                  <CheckCircle2
                    className="mt-0.5 h-4 w-4 shrink-0 text-emerald-600"
                    aria-hidden="true"
                  />
                  <span>{action}</span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="mt-2 text-sm text-slate-500">
              Continue verifying unexpected claims independently.
            </p>
          )}
        </div>
      </div>

      {/* Processed Masked Text Preview */}
      {analysis.processed_text && (
        <details className="mt-4 rounded-xl border border-slate-200 bg-slate-50 px-3.5 py-2.5">
          <summary className="cursor-pointer text-xs font-semibold text-slate-700">
            View processed &amp; privacy-masked text ({analysis.character_count}{" "}
            chars)
          </summary>
          <pre className="mt-2 whitespace-pre-wrap break-words font-sans text-xs leading-relaxed text-slate-600">
            {analysis.processed_text}
          </pre>
        </details>
      )}
    </section>
  );
}
