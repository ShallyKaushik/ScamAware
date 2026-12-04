import { useEffect, useState } from "react";
import { Loader2, RefreshCw, Upload, X } from "lucide-react";

const INPUT_TABS = [
  { id: "text", label: "Text" },
  { id: "image", label: "Image Upload" },
  { id: "url", label: "URL" },
];

const LANGUAGES = [
  { id: "en", label: "English" },
  { id: "hi", label: "हिन्दी (Hindi)" },
];

const FORMATS = [
  { id: "carousel", label: "Carousel", spec: "5–8 PNG slides · ZIP" },
  { id: "poster", label: "Poster", spec: "PNG + A4 PDF" },
  { id: "reel", label: "Reel", spec: "9:16 MP4 · Voiceover" },
];

const SAMPLE_TEXT =
  "Urgent HR Alert! You are selected for a part-time work-from-home job with Rs 3000 daily income. Pay Rs 500 registration fee to fakehr@okicici or call +91 9876543210 within 2 hours.";

export default function InputPanel({
  inputType,
  onInputTypeChange,
  text,
  onTextChange,
  url,
  onUrlChange,
  file,
  onFileChange,
  language,
  onLanguageChange,
  format,
  onFormatChange,
  onAnalyze,
  onRegenerate,
  isAnalyzing,
  isBatchRunning,
  batchState,
  hasAnalysis,
}) {
  const [previewUrl, setPreviewUrl] = useState(null);

  useEffect(() => {
    if (!file) {
      setPreviewUrl(null);
      return undefined;
    }
    const objectUrl = URL.createObjectURL(file);
    setPreviewUrl(objectUrl);
    return () => URL.revokeObjectURL(objectUrl);
  }, [file]);

  const handleFileSelect = (event) => {
    const selected = event.target.files?.[0] ?? null;
    onFileChange(selected);
  };

  const canAnalyze =
    !isAnalyzing &&
    !isBatchRunning &&
    ((inputType === "text" && text.trim().length > 0) ||
      (inputType === "url" && url.trim().length > 0) ||
      (inputType === "image" && Boolean(file)));

  const itemStatusFor = (fmt, lang) =>
    batchState?.items?.[`${fmt}_${lang}`]?.status || null;

  return (
    <div className="rounded-lg border border-slate-200 bg-white">
      {/* Section 1: Content Submission */}
      <section id="submit-section" className="p-5 sm:p-6">
        <div className="mb-4">
          <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">
            Step 1 · Input Inspection
          </p>
          <h2 className="mt-1 text-base font-semibold text-slate-900">
            Submit Content to Analyze
          </h2>
          <p className="mt-1 text-sm text-slate-600">
            Analyze automatically masks personal data, assesses risk, and builds
            all 6 English &amp; Hindi awareness assets in one pass.
          </p>
        </div>

        {/* Underline Tabs */}
        <div
          role="tablist"
          aria-label="Input type"
          className="mb-4 flex border-b border-slate-200"
        >
          {INPUT_TABS.map((tab) => {
            const active = inputType === tab.id;
            return (
              <button
                key={tab.id}
                type="button"
                role="tab"
                aria-selected={active}
                onClick={() => onInputTypeChange(tab.id)}
                className={`-mb-px border-b-2 px-4 py-2.5 text-sm font-medium transition-colors focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-700 ${
                  active
                    ? "border-[#1d4ed8] font-semibold text-slate-900"
                    : "border-transparent text-slate-500 hover:border-slate-300 hover:text-slate-800"
                }`}
              >
                {tab.label}
              </button>
            );
          })}
        </div>

        {/* Tab Panels */}
        <div className="mb-5">
          {inputType === "text" && (
            <div>
              <div className="mb-1.5 flex items-center justify-between">
                <label
                  htmlFor="scam-text-input"
                  className="text-xs font-semibold uppercase tracking-wide text-slate-600"
                >
                  Message, SMS, or Job Offer
                </label>
                <button
                  type="button"
                  onClick={() => onTextChange(SAMPLE_TEXT)}
                  className="text-xs font-medium text-[#1d4ed8] hover:text-blue-800 hover:underline focus:outline-none"
                >
                  Load sample scam
                </button>
              </div>
              <textarea
                id="scam-text-input"
                rows={5}
                value={text}
                onChange={(e) => onTextChange(e.target.value)}
                placeholder="Paste a suspicious SMS, WhatsApp forward, email snippet, or job offer..."
                className="w-full rounded-md border border-slate-300 bg-white px-3 py-2.5 text-sm text-slate-900 placeholder:text-slate-400 focus:border-[#1d4ed8] focus:outline-none focus:ring-1 focus:ring-[#1d4ed8]"
              />
              <p className="mt-1.5 text-xs text-slate-500">
                {text.trim().length} characters · Minimum 5 required
              </p>
            </div>
          )}

          {inputType === "image" && (
            <div>
              <label
                htmlFor="scam-image-input"
                className="mb-1.5 block text-xs font-semibold uppercase tracking-wide text-slate-600"
              >
                Screenshot File (PNG, JPG, WEBP, BMP, TIFF · Max 5 MB)
              </label>
              {!file ? (
                <label
                  htmlFor="scam-image-input"
                  className="flex cursor-pointer flex-col items-center justify-center rounded-md border border-dashed border-slate-300 bg-slate-50 px-4 py-7 text-center transition-colors hover:border-[#1d4ed8] hover:bg-slate-100/70"
                >
                  <Upload
                    className="mb-2 h-5 w-5 text-slate-500"
                    aria-hidden="true"
                  />
                  <span className="text-sm font-medium text-slate-800">
                    Select screenshot image
                  </span>
                  <span className="mt-1 text-xs text-slate-500">
                    Text is extracted locally with Tesseract OCR
                  </span>
                  <input
                    id="scam-image-input"
                    type="file"
                    accept=".png,.jpg,.jpeg,.webp,.bmp,.tiff,image/png,image/jpeg,image/webp,image/bmp,image/tiff"
                    onChange={handleFileSelect}
                    className="sr-only"
                  />
                </label>
              ) : (
                <div className="rounded-md border border-slate-200 bg-slate-50 p-3">
                  <div className="flex items-start justify-between gap-3">
                    <div className="min-w-0">
                      <p className="truncate text-sm font-medium text-slate-900">
                        {file.name}
                      </p>
                      <p className="text-xs text-slate-500">
                        {(file.size / 1024).toFixed(1)} KB
                      </p>
                    </div>
                    <button
                      type="button"
                      onClick={() => onFileChange(null)}
                      aria-label="Remove selected image"
                      className="rounded p-1 text-slate-500 hover:bg-slate-200 hover:text-slate-800"
                    >
                      <X className="h-4 w-4" />
                    </button>
                  </div>
                  {previewUrl && (
                    <img
                      src={previewUrl}
                      alt="Uploaded screenshot preview"
                      className="mt-3 max-h-40 w-full rounded border border-slate-200 bg-white object-contain"
                    />
                  )}
                </div>
              )}
            </div>
          )}

          {inputType === "url" && (
            <div>
              <label
                htmlFor="scam-url-input"
                className="mb-1.5 block text-xs font-semibold uppercase tracking-wide text-slate-600"
              >
                Public News or Scam Advisory URL
              </label>
              <input
                id="scam-url-input"
                type="url"
                value={url}
                onChange={(e) => onUrlChange(e.target.value)}
                placeholder="https://consumer.ftc.gov/articles/how-recognize-and-avoid-phishing-scams"
                className="w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 placeholder:text-slate-400 focus:border-[#1d4ed8] focus:outline-none focus:ring-1 focus:ring-[#1d4ed8]"
              />
              <p className="mt-1.5 text-xs text-slate-500">
                Extracts static HTML article text only — links are never opened
                or executed.
              </p>
            </div>
          )}
        </div>

        {/* Analyze Action */}
        <div className="flex flex-wrap items-center justify-between gap-3">
          <span className="text-xs text-slate-500">
            Masks phone, email, UPI &amp; account numbers
          </span>
          <button
            type="button"
            onClick={onAnalyze}
            disabled={!canAnalyze}
            aria-busy={isAnalyzing || isBatchRunning}
            className="inline-flex min-w-[160px] items-center justify-center gap-2 rounded-md bg-[#0f2942] px-5 py-2 text-sm font-semibold text-white transition-colors hover:bg-[#163a5c] focus:outline-none focus-visible:ring-2 focus-visible:ring-[#1d4ed8] focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:bg-slate-200 disabled:text-slate-500"
          >
            {isAnalyzing ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
                <span>Analyzing...</span>
              </>
            ) : isBatchRunning ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
                <span>Building Assets...</span>
              </>
            ) : (
              <span>Analyze &amp; Build All</span>
            )}
          </button>
        </div>
      </section>

      {/* Section 2: Instant Output Switcher & Regenerate */}
      <section
        id="awareness-section"
        className="border-t border-slate-200 bg-slate-50/40 p-5 sm:p-6"
      >
        <div className="mb-4">
          <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">
            Step 2 · Cached Output Viewer
          </p>
          <h2 className="mt-1 text-base font-semibold text-slate-900">
            Switch Language &amp; Format Instantly
          </h2>
          <p className="mt-1 text-xs text-slate-500">
            Switching tabs reads directly from cached outputs without extra AI
            calls.
          </p>
        </div>

        {/* Language Segmented Control */}
        <div className="mb-4">
          <span className="mb-1.5 block text-xs font-semibold uppercase tracking-wide text-slate-600">
            Language
          </span>
          <div className="grid grid-cols-2 overflow-hidden rounded-md border border-slate-300 bg-white">
            {LANGUAGES.map((lang, idx) => {
              const active = language === lang.id;
              return (
                <button
                  key={lang.id}
                  type="button"
                  aria-pressed={active}
                  onClick={() => onLanguageChange(lang.id)}
                  className={`px-3 py-2 text-sm font-medium transition-colors focus:outline-none focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-[#1d4ed8] ${
                    idx > 0 ? "border-l border-slate-300" : ""
                  } ${
                    active
                      ? "bg-[#0f2942] font-semibold text-white"
                      : "bg-white text-slate-700 hover:bg-slate-50"
                  }`}
                >
                  {lang.label}
                </button>
              );
            })}
          </div>
        </div>

        {/* Format Selector */}
        <div className="mb-5">
          <span className="mb-1.5 block text-xs font-semibold uppercase tracking-wide text-slate-600">
            Output Format
          </span>
          <div className="grid grid-cols-3 gap-2">
            {FORMATS.map((item) => {
              const active = format === item.id;
              const status = itemStatusFor(item.id, language);
              return (
                <button
                  key={item.id}
                  type="button"
                  aria-pressed={active}
                  onClick={() => onFormatChange(item.id)}
                  className={`rounded-md border px-3 py-2.5 text-left transition-colors focus:outline-none focus-visible:ring-2 focus-visible:ring-[#1d4ed8] ${
                    active
                      ? "border-[#1d4ed8] bg-blue-50/70 text-slate-900 ring-1 ring-[#1d4ed8]"
                      : "border-slate-300 bg-white text-slate-700 hover:border-slate-400"
                  }`}
                >
                  <div className="flex items-center justify-between gap-1">
                    <span className="text-sm font-semibold">{item.label}</span>
                    {status === "completed" && (
                      <span
                        className="h-2 w-2 rounded-full bg-emerald-600"
                        title="Ready"
                      />
                    )}
                    {(status === "generating" ||
                      status === "rendering" ||
                      status === "pending") && (
                      <Loader2 className="h-3 w-3 animate-spin text-[#1d4ed8]" />
                    )}
                    {status === "failed" && (
                      <span
                        className="h-2 w-2 rounded-full bg-red-600"
                        title="Failed"
                      />
                    )}
                  </div>
                  <div className="mt-0.5 text-[11px] leading-tight text-slate-500">
                    {item.spec}
                  </div>
                </button>
              );
            })}
          </div>
        </div>

        {/* Explicit Regenerate Action */}
        <div className="flex flex-wrap items-center justify-between gap-3">
          <span className="text-xs text-slate-500">
            {batchState
              ? `${batchState.completed_count} of ${batchState.total_count} outputs ready`
              : hasAnalysis
                ? "Ready"
                : "Run Analyze to generate all 6 assets"}
          </span>
          <button
            type="button"
            onClick={onRegenerate}
            disabled={!hasAnalysis || isBatchRunning || isAnalyzing}
            aria-busy={isBatchRunning}
            className="inline-flex min-w-[140px] items-center justify-center gap-2 rounded-md border border-slate-300 bg-white px-4 py-2 text-sm font-semibold text-slate-800 transition-colors hover:bg-slate-100 focus:outline-none focus-visible:ring-2 focus-visible:ring-[#1d4ed8] disabled:cursor-not-allowed disabled:bg-slate-100 disabled:text-slate-400"
          >
            {isBatchRunning ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
                <span>Generating...</span>
              </>
            ) : (
              <>
                <RefreshCw className="h-3.5 w-3.5" aria-hidden="true" />
                <span>Regenerate</span>
              </>
            )}
          </button>
        </div>
      </section>
    </div>
  );
}
