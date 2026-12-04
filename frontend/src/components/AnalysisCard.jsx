import { Check } from "lucide-react";

const RISK_STYLES = {
  High: "border-red-300 bg-red-50 text-red-900",
  Medium: "border-amber-300 bg-amber-50 text-amber-900",
  Low: "border-emerald-300 bg-emerald-50 text-emerald-900",
};

export default function AnalysisCard({ analysis, isLoading }) {
  if (isLoading) {
    return (
      <section
        aria-label="Analysis loading"
        className="rounded-lg border border-slate-200 bg-white p-6"
      >
        <div className="animate-pulse space-y-4">
          <div className="flex items-center justify-between">
            <div className="h-5 w-48 rounded bg-slate-200" />
            <div className="h-5 w-20 rounded bg-slate-200" />
          </div>
          <div className="h-3.5 w-full rounded bg-slate-100" />
          <div className="h-3.5 w-5/6 rounded bg-slate-100" />
          <div className="grid gap-4 pt-3 sm:grid-cols-2">
            <div className="h-24 rounded bg-slate-100" />
            <div className="h-24 rounded bg-slate-100" />
          </div>
        </div>
      </section>
    );
  }

  if (!analysis) {
    return (
      <section
        aria-label="Scam assessment report placeholder"
        className="rounded-lg border border-slate-200 bg-white p-6"
      >
        <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-400">
          Assessment Report
        </p>
        <h3 className="mt-1 text-base font-semibold text-slate-900">
          Awaiting Input Submission
        </h3>
        <p className="mt-1.5 max-w-xl text-sm text-slate-600">
          Submit a suspicious message, screenshot, or advisory URL and select{" "}
          <span className="font-medium text-slate-800">Analyze</span> to review
          scam classification, risk level, warning indicators, and safe actions.
        </p>
      </section>
    );
  }

  const riskBadgeClass =
    RISK_STYLES[analysis.risk_level] ||
    "border-slate-300 bg-slate-100 text-slate-800";

  return (
    <section
      aria-label="Scam assessment report"
      className="overflow-hidden rounded-lg border border-slate-200 bg-white"
    >
      {/* Report Header */}
      <div className="border-b border-slate-200 bg-slate-50/70 px-5 py-4 sm:px-6">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">
              Scam Assessment Report
            </p>
            <h3 className="mt-0.5 text-lg font-bold text-slate-900 sm:text-xl">
              {analysis.scam_category}
            </h3>
          </div>

          <span
            className={`inline-flex items-center rounded border px-2.5 py-1 text-xs font-semibold uppercase tracking-wide ${riskBadgeClass}`}
          >
            {analysis.risk_level} Risk
          </span>
        </div>

        <div className="mt-2.5 flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-slate-600">
          <span>
            Engine:{" "}
            <strong className="font-semibold text-slate-800">
              {analysis.analysis_source === "gemini"
                ? "Gemini AI"
                : "Rule-Based Fallback"}
            </strong>
          </span>
          <span>
            Input:{" "}
            <strong className="font-semibold uppercase text-slate-800">
              {analysis.input_type}
            </strong>
          </span>
          {analysis.privacy_masked && (
            <span>
              Redacted:{" "}
              <strong className="font-semibold text-slate-800">
                {analysis.masked_fields.join(", ").replaceAll("_", " ")}
              </strong>
            </span>
          )}
        </div>
      </div>

      {/* Fallback Notice */}
      {analysis.analysis_source === "rule_based_fallback" &&
        analysis.fallback_reason && (
          <div className="border-b border-amber-200 bg-amber-50/70 px-5 py-2.5 text-xs text-amber-950 sm:px-6">
            <span className="font-semibold">Rule-based fallback active:</span>{" "}
            {analysis.fallback_reason}
          </div>
        )}

      {/* Executive Explanation */}
      <div className="px-5 py-4 sm:px-6">
        <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-500">
          Summary
        </h4>
        <p className="mt-1.5 text-sm leading-relaxed text-slate-700">
          {analysis.explanation}
        </p>
      </div>

      {/* Warning Signs & Recommended Actions */}
      <div className="grid divide-y divide-slate-200 border-t border-slate-200 md:grid-cols-2 md:divide-x md:divide-y-0">
        <div className="p-5 sm:p-6">
          <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-500">
            Observed Warning Signs
          </h4>
          {analysis.indicators?.length > 0 ? (
            <ul className="mt-3 space-y-2.5 text-sm text-slate-700">
              {analysis.indicators.map((item, index) => (
                <li key={index} className="flex items-start gap-2.5">
                  <span
                    className="mt-2 h-1.5 w-1.5 shrink-0 bg-amber-600"
                    aria-hidden="true"
                  />
                  <span>{item}</span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="mt-2.5 text-sm text-slate-500">
              No clear scam indicators identified.
            </p>
          )}
        </div>

        <div className="p-5 sm:p-6">
          <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-500">
            Recommended Safe Actions
          </h4>
          {analysis.recommended_actions?.length > 0 ? (
            <ul className="mt-3 space-y-2.5 text-sm text-slate-700">
              {analysis.recommended_actions.map((action, index) => (
                <li key={index} className="flex items-start gap-2">
                  <Check
                    className="mt-0.5 h-4 w-4 shrink-0 text-[#0f2942]"
                    aria-hidden="true"
                  />
                  <span>{action}</span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="mt-2.5 text-sm text-slate-500">
              Verify unexpected claims independently through official channels.
            </p>
          )}
        </div>
      </div>

      {/* Processed Masked Text */}
      {analysis.processed_text && (
        <details className="border-t border-slate-200 bg-slate-50/70 px-5 py-3 sm:px-6">
          <summary className="cursor-pointer text-xs font-medium text-slate-700 hover:text-slate-900">
            Inspect privacy-masked input ({analysis.character_count} characters)
          </summary>
          <pre className="mt-2.5 whitespace-pre-wrap break-words font-sans text-xs leading-relaxed text-slate-600">
            {analysis.processed_text}
          </pre>
        </details>
      )}
    </section>
  );
}
