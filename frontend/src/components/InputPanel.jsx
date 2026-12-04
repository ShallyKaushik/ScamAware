import { useEffect, useState } from "react";
import {
  FileText,
  Image as ImageIcon,
  Link as LinkIcon,
  Loader2,
  Search,
  Sparkles,
  Upload,
  X,
} from "lucide-react";

const INPUT_TABS = [
  { id: "text", label: "Text", icon: FileText },
  { id: "image", label: "Image Upload", icon: ImageIcon },
  { id: "url", label: "URL", icon: LinkIcon },
];

const LANGUAGES = [
  { id: "en", label: "English", native: "EN" },
  { id: "hi", label: "Hindi", native: "हिन्दी" },
];

const FORMATS = [
  { id: "carousel", label: "Carousel", hint: "5–8 Instagram slides" },
  { id: "poster", label: "Poster", hint: "Static awareness copy" },
  { id: "reel", label: "Reel", hint: "15–45s video script" },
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
  onGenerate,
  isAnalyzing,
  isGenerating,
  generationStatus,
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
    ((inputType === "text" && text.trim().length > 0) ||
      (inputType === "url" && url.trim().length > 0) ||
      (inputType === "image" && Boolean(file)));

  return (
    <section
      aria-label="Input and generation controls"
      className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-6"
    >
      <div className="mb-5">
        <h2 className="text-base font-semibold text-slate-900">
          1. Submit Suspicious Content
        </h2>
        <p className="mt-1 text-sm text-slate-600">
          Choose text, screenshot image, or a public article/advisory URL. Sensitive
          PII is masked before AI analysis.
        </p>
      </div>

      {/* Input Type Tabs */}
      <div
        role="tablist"
        aria-label="Input type"
        className="mb-4 grid grid-cols-3 gap-2 rounded-xl bg-slate-100 p-1"
      >
        {INPUT_TABS.map((tab) => {
          const Icon = tab.icon;
          const active = inputType === tab.id;
          return (
            <button
              key={tab.id}
              type="button"
              role="tab"
              aria-selected={active}
              onClick={() => onInputTypeChange(tab.id)}
              className={`flex items-center justify-center gap-2 rounded-lg px-3 py-2 text-sm font-medium transition focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-600 ${
                active
                  ? "bg-white text-indigo-700 shadow-sm"
                  : "text-slate-600 hover:text-slate-900"
              }`}
            >
              <Icon className="h-4 w-4 shrink-0" aria-hidden="true" />
              <span className="truncate">{tab.label}</span>
            </button>
          );
        })}
      </div>

      {/* Input Area */}
      <div className="mb-6">
        {inputType === "text" && (
          <div>
            <div className="mb-2 flex items-center justify-between">
              <label
                htmlFor="scam-text-input"
                className="text-sm font-medium text-slate-700"
              >
                Message, SMS, or Job Offer Text
              </label>
              <button
                type="button"
                onClick={() => onTextChange(SAMPLE_TEXT)}
                className="text-xs font-medium text-indigo-600 hover:text-indigo-700 focus:outline-none focus-visible:underline"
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
              className="w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-slate-900 placeholder:text-slate-400 focus:border-indigo-600 focus:outline-none focus:ring-2 focus:ring-indigo-600/20"
            />
            <p className="mt-1.5 text-xs text-slate-500">
              {text.trim().length} characters (minimum 5 characters required)
            </p>
          </div>
        )}

        {inputType === "image" && (
          <div>
            <label
              htmlFor="scam-image-input"
              className="mb-2 block text-sm font-medium text-slate-700"
            >
              Screenshot Image (PNG, JPG, WEBP, BMP, TIFF — max 5 MB)
            </label>
            {!file ? (
              <label
                htmlFor="scam-image-input"
                className="flex cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed border-slate-300 bg-slate-50 px-4 py-8 text-center transition hover:border-indigo-400 hover:bg-indigo-50/40"
              >
                <Upload className="mb-2 h-7 w-7 text-indigo-600" aria-hidden="true" />
                <span className="text-sm font-medium text-slate-800">
                  Click to upload a screenshot
                </span>
                <span className="mt-1 text-xs text-slate-500">
                  Text is extracted locally using Tesseract OCR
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
              <div className="rounded-xl border border-slate-200 bg-slate-50 p-3">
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
                    className="rounded-lg p-1 text-slate-500 hover:bg-slate-200 hover:text-slate-800"
                  >
                    <X className="h-4 w-4" />
                  </button>
                </div>
                {previewUrl && (
                  <img
                    src={previewUrl}
                    alt="Uploaded screenshot preview"
                    className="mt-3 max-h-44 w-full rounded-lg border border-slate-200 bg-white object-contain"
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
              className="mb-2 block text-sm font-medium text-slate-700"
            >
              Public News Article or Scam Advisory URL
            </label>
            <input
              id="scam-url-input"
              type="url"
              value={url}
              onChange={(e) => onUrlChange(e.target.value)}
              placeholder="https://consumer.ftc.gov/articles/how-recognize-and-avoid-phishing-scams"
              className="w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-slate-900 placeholder:text-slate-400 focus:border-indigo-600 focus:outline-none focus:ring-2 focus:ring-indigo-600/20"
            />
            <p className="mt-1.5 text-xs text-slate-500">
              Extracts static readable article text only — links are never opened in
              a browser or executed.
            </p>
          </div>
        )}
      </div>

      {/* Analyze Button */}
      <button
        type="button"
        onClick={onAnalyze}
        disabled={!canAnalyze}
        aria-busy={isAnalyzing}
        className="flex w-full items-center justify-center gap-2 rounded-xl bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-700 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-600 focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:bg-slate-300 disabled:text-slate-500"
      >
        {isAnalyzing ? (
          <>
            <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
            <span>Analyzing Content...</span>
          </>
        ) : (
          <>
            <Search className="h-4 w-4" aria-hidden="true" />
            <span>Analyze</span>
          </>
        )}
      </button>

      {/* Divider */}
      <hr className="my-6 border-slate-200" />

      {/* Awareness Content Options */}
      <div className="space-y-4">
        <div>
          <h2 className="text-base font-semibold text-slate-900">
            2. Generate Awareness Content
          </h2>
          <p className="mt-1 text-sm text-slate-600">
            Select output language and format based on the analysis result.
          </p>
        </div>

        {/* Language Selector */}
        <div>
          <span className="mb-2 block text-sm font-medium text-slate-700">
            Language
          </span>
          <div className="grid grid-cols-2 gap-2">
            {LANGUAGES.map((lang) => {
              const active = language === lang.id;
              return (
                <button
                  key={lang.id}
                  type="button"
                  aria-pressed={active}
                  onClick={() => onLanguageChange(lang.id)}
                  className={`flex items-center justify-between rounded-xl border px-3.5 py-2 text-sm font-medium transition focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-600 ${
                    active
                      ? "border-indigo-600 bg-indigo-50 text-indigo-800"
                      : "border-slate-200 bg-white text-slate-700 hover:border-slate-300 hover:bg-slate-50"
                  }`}
                >
                  <span>{lang.label}</span>
                  <span className="text-xs font-semibold opacity-80">
                    {lang.native}
                  </span>
                </button>
              );
            })}
          </div>
        </div>

        {/* Format Selector */}
        <div>
          <span className="mb-2 block text-sm font-medium text-slate-700">
            Output Format
          </span>
          <div className="grid grid-cols-3 gap-2">
            {FORMATS.map((item) => {
              const active = format === item.id;
              return (
                <button
                  key={item.id}
                  type="button"
                  aria-pressed={active}
                  onClick={() => onFormatChange(item.id)}
                  className={`rounded-xl border px-3 py-2.5 text-left transition focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-600 ${
                    active
                      ? "border-indigo-600 bg-indigo-50 text-indigo-900"
                      : "border-slate-200 bg-white text-slate-700 hover:border-slate-300 hover:bg-slate-50"
                  }`}
                >
                  <div className="text-sm font-semibold">{item.label}</div>
                  <div className="mt-0.5 text-[11px] text-slate-500">
                    {item.hint}
                  </div>
                </button>
              );
            })}
          </div>
        </div>

        {/* Generate Button */}
        <button
          type="button"
          onClick={onGenerate}
          disabled={!hasAnalysis || isGenerating}
          aria-busy={isGenerating}
          className="flex w-full items-center justify-center gap-2 rounded-xl bg-slate-900 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-slate-800 focus:outline-none focus-visible:ring-2 focus-visible:ring-slate-900 focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:bg-slate-200 disabled:text-slate-500"
        >
          {isGenerating ? (
            <>
              <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
              <span>{generationStatus || "Generating Content..."}</span>
            </>
          ) : (
            <>
              <Sparkles className="h-4 w-4" aria-hidden="true" />
              <span>Generate</span>
            </>
          )}
        </button>
        {!hasAnalysis && (
          <p className="text-center text-xs text-slate-500">
            Run <span className="font-medium text-slate-700">Analyze</span> first
            to unlock content generation.
          </p>
        )}
      </div>
    </section>
  );
}
