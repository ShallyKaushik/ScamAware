import { useEffect, useRef, useState } from "react";
import { Check, Copy, Download, Loader2, RefreshCw } from "lucide-react";

function formatCopyText(generated) {
  const { content, format } = generated;
  if (format === "carousel") {
    const slides = content.slides
      .map((s) => `Slide ${s.slide_number}: ${s.text}`)
      .join("\n");
    return `${slides}\n\n${content.official_guidance}\n${content.branding}`;
  }
  if (format === "poster") {
    const signs = content.warning_signs.map((w) => `- ${w}`).join("\n");
    return `${content.headline}\n\nWarning Signs:\n${signs}\n\nSafety Action:\n${content.safety_action}\n\n${content.official_guidance}\n${content.branding}`;
  }
  const scenes = content.scenes
    .map(
      (sc) =>
        `Scene ${sc.scene_number} (${sc.duration_seconds}s)\nVisual: ${sc.visual_cue}\nVoiceover: ${sc.voiceover}\nCaption: ${sc.caption}`
    )
    .join("\n\n");
  return `Reel (${content.duration_seconds}s)\nHook: ${content.opening_hook}\n\n${scenes}\n\n${content.official_guidance}\n${content.branding}`;
}

function downloadUrl(url) {
  return `${url}?download=1`;
}

const ITEM_ORDER = [
  { key: "carousel_en", format: "carousel", language: "en", label: "EN Carousel" },
  { key: "carousel_hi", format: "carousel", language: "hi", label: "HI Carousel" },
  { key: "poster_en", format: "poster", language: "en", label: "EN Poster" },
  { key: "poster_hi", format: "poster", language: "hi", label: "HI Poster" },
  { key: "reel_en", format: "reel", language: "en", label: "EN Reel" },
  { key: "reel_hi", format: "reel", language: "hi", label: "HI Reel" },
];

export default function ContentPreview({
  batchState,
  format,
  language,
  onSelectSlot,
  onRegenerate,
  isAnalyzing,
}) {
  const [copied, setCopied] = useState(false);
  const [videoReady, setVideoReady] = useState(false);
  const videoRef = useRef(null);
  const initializedVideoUrlRef = useRef(null);

  const activeKey = `${format}_${language}`;
  const activeItem = batchState?.items?.[activeKey] || null;
  const generated = activeItem?.generated || null;
  const renderedAssets = activeItem?.rendered || null;
  const videoUrl = renderedAssets?.video_url || null;

  useEffect(() => {
    setVideoReady(false);
    initializedVideoUrlRef.current = null;
  }, [videoUrl]);

  const handleVideoLoadedData = () => {
    const el = videoRef.current;
    if (!el) return;
    setVideoReady(true);
    if (
      videoUrl &&
      initializedVideoUrlRef.current !== videoUrl &&
      el.currentTime < 0.5 &&
      el.duration > 0.7
    ) {
      initializedVideoUrlRef.current = videoUrl;
      el.currentTime = 0.6;
    }
  };

  const handleCopy = async () => {
    if (!generated) return;
    try {
      await navigator.clipboard.writeText(formatCopyText(generated));
      setCopied(true);
      setTimeout(() => setCopied(false), 1800);
    } catch {
      // Clipboard unavailable
    }
  };

  if (isAnalyzing) {
    return (
      <section
        aria-label="Waiting for scam analysis"
        className="rounded-lg border border-slate-200 bg-white p-6"
      >
        <div className="flex items-center gap-2.5 text-sm font-medium text-[#0f2942]">
          <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
          <span>Analyzing input before generating awareness assets...</span>
        </div>
      </section>
    );
  }

  if (!batchState) {
    return (
      <section
        aria-label="Awareness output placeholder"
        className="rounded-lg border border-slate-200 bg-white p-6"
      >
        <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-400">
          Awareness Output
        </p>
        <h3 className="mt-1 text-base font-semibold text-slate-900">
          No Material Generated Yet
        </h3>
        <p className="mt-1.5 max-w-xl text-sm text-slate-600">
          Click{" "}
          <span className="font-medium text-slate-800">
            Analyze &amp; Build All
          </span>{" "}
          to automatically generate and cache English and Hindi Carousels,
          Posters, and Reels in one workflow.
        </p>
      </section>
    );
  }

  const formatLabel = format.charAt(0).toUpperCase() + format.slice(1);
  const itemStatus = activeItem?.status || "pending";
  const isItemLoading =
    itemStatus === "pending" ||
    itemStatus === "generating" ||
    itemStatus === "rendering";

  return (
    <section
      aria-label="Generated awareness visuals"
      className="overflow-hidden rounded-lg border border-slate-200 bg-white"
    >
      {/* Batch Progress & Quick Slot Bar */}
      <div className="border-b border-slate-200 bg-slate-50 px-5 py-3 sm:px-6">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2 text-xs font-medium text-slate-700">
            {batchState.status === "running" && (
              <Loader2 className="h-3.5 w-3.5 animate-spin text-[#1d4ed8]" />
            )}
            <span>
              {batchState.status === "running"
                ? `Building all 6 awareness outputs (${batchState.completed_count}/${batchState.total_count} ready)...`
                : batchState.cached
                  ? `Loaded from cache (${batchState.completed_count}/${batchState.total_count} ready)`
                  : `All outputs processed (${batchState.completed_count}/${batchState.total_count} ready${
                      batchState.failed_count > 0
                        ? `, ${batchState.failed_count} failed`
                        : ""
                    })`}
            </span>
          </div>
          <div className="flex flex-wrap gap-1.5">
            {ITEM_ORDER.map((slot) => {
              const st = batchState.items?.[slot.key]?.status || "pending";
              const isSelected = slot.key === activeKey;
              let dotClass = "bg-slate-300";
              if (st === "completed") dotClass = "bg-emerald-600";
              else if (st === "failed") dotClass = "bg-red-600";
              else if (st === "generating" || st === "rendering")
                dotClass = "bg-[#1d4ed8] animate-pulse";

              return (
                <button
                  key={slot.key}
                  type="button"
                  onClick={() => onSelectSlot(slot.format, slot.language)}
                  className={`inline-flex items-center gap-1.5 rounded border px-2 py-1 text-[11px] font-medium transition-colors ${
                    isSelected
                      ? "border-[#1d4ed8] bg-white font-semibold text-slate-900"
                      : "border-slate-200 bg-white/70 text-slate-600 hover:border-slate-300 hover:text-slate-900"
                  }`}
                >
                  <span className={`h-1.5 w-1.5 rounded-full ${dotClass}`} />
                  <span>{slot.label}</span>
                </button>
              );
            })}
          </div>
        </div>
      </div>

      {/* Selected Format Header */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-200 bg-white px-5 py-4 sm:px-6">
        <div>
          <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">
            Awareness Output
          </p>
          <div className="mt-0.5 flex flex-wrap items-center gap-x-3 gap-y-1">
            <h3 className="text-base font-bold text-slate-900">
              {formatLabel} · {language === "hi" ? "Hindi (हिन्दी)" : "English"}
            </h3>
            {generated && (
              <span className="text-xs text-slate-500">
                {generated.generation_source === "gemini"
                  ? "Generated with Gemini AI"
                  : "Rule-Based Fallback"}
              </span>
            )}
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {renderedAssets?.format === "carousel" && (
            <a
              href={downloadUrl(renderedAssets.zip_url)}
              download="carousel_slides.zip"
              className="inline-flex items-center gap-1.5 rounded-md bg-[#0f2942] px-3 py-1.5 text-xs font-semibold text-white transition-colors hover:bg-[#163a5c]"
            >
              <Download className="h-3.5 w-3.5" aria-hidden="true" />
              <span>Download ZIP</span>
            </a>
          )}

          {renderedAssets?.format === "poster" && (
            <>
              <a
                href={downloadUrl(renderedAssets.png_url)}
                download="poster.png"
                className="inline-flex items-center gap-1.5 rounded-md bg-[#0f2942] px-3 py-1.5 text-xs font-semibold text-white transition-colors hover:bg-[#163a5c]"
              >
                <Download className="h-3.5 w-3.5" aria-hidden="true" />
                <span>Download PNG</span>
              </a>
              <a
                href={downloadUrl(renderedAssets.pdf_url)}
                download="poster.pdf"
                className="inline-flex items-center gap-1.5 rounded-md bg-[#1d4ed8] px-3 py-1.5 text-xs font-semibold text-white transition-colors hover:bg-[#1e40af]"
              >
                <Download className="h-3.5 w-3.5" aria-hidden="true" />
                <span>Download A4 PDF</span>
              </a>
            </>
          )}

          {renderedAssets?.format === "reel" && (
            <a
              href={downloadUrl(renderedAssets.video_url)}
              download="reel.mp4"
              className="inline-flex items-center gap-1.5 rounded-md bg-[#0f2942] px-3 py-1.5 text-xs font-semibold text-white transition-colors hover:bg-[#163a5c]"
            >
              <Download className="h-3.5 w-3.5" aria-hidden="true" />
              <span>Download MP4</span>
            </a>
          )}

          {generated && (
            <button
              type="button"
              onClick={handleCopy}
              className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 transition-colors hover:bg-slate-50 focus:outline-none focus-visible:ring-2 focus-visible:ring-[#1d4ed8]"
            >
              {copied ? (
                <>
                  <Check className="h-3.5 w-3.5 text-emerald-600" />
                  <span>Copied</span>
                </>
              ) : (
                <>
                  <Copy className="h-3.5 w-3.5" />
                  <span>Copy Text</span>
                </>
              )}
            </button>
          )}
        </div>
      </div>

      {generated?.generation_source === "rule_based_fallback" &&
        generated.fallback_reason && (
          <div className="border-b border-amber-200 bg-amber-50/70 px-5 py-2.5 text-xs text-amber-950 sm:px-6">
            <span className="font-semibold">Rule-based fallback template:</span>{" "}
            {generated.fallback_reason}
          </div>
        )}

      {/* Active Slot Loading */}
      {isItemLoading && (
        <div className="p-5 sm:p-6">
          <div className="rounded-md border border-slate-200 bg-slate-50 p-4">
            <div className="flex items-center gap-2.5 text-sm font-medium text-slate-800">
              <Loader2 className="h-4 w-4 animate-spin text-[#1d4ed8]" />
              <span>
                {itemStatus === "generating"
                  ? `Writing ${language === "hi" ? "Hindi" : "English"} ${formatLabel} content...`
                  : itemStatus === "rendering"
                    ? `Rendering ${formatLabel} downloadable assets...`
                    : `Queued ${formatLabel} (${language.toUpperCase()})...`}
              </span>
            </div>
            <div className="mt-3 h-1.5 w-full overflow-hidden rounded bg-slate-200">
              <div className="h-full w-2/3 animate-pulse rounded bg-[#1d4ed8]" />
            </div>
          </div>
        </div>
      )}

      {/* Active Slot Error */}
      {itemStatus === "failed" && (
        <div className="p-5 sm:p-6">
          <div
            role="alert"
            className="flex flex-wrap items-center justify-between gap-3 rounded-md border border-red-200 bg-red-50 px-4 py-3 text-xs text-red-900"
          >
            <span className="min-w-0 flex-1 break-words">
              <strong className="font-semibold">
                {formatLabel} ({language.toUpperCase()}) failed:
              </strong>{" "}
              {activeItem?.error || "Rendering failed."}
            </span>
            <button
              type="button"
              onClick={onRegenerate}
              className="inline-flex items-center gap-1.5 rounded border border-red-300 bg-white px-2.5 py-1 font-semibold text-red-800 hover:bg-red-100"
            >
              <RefreshCw className="h-3 w-3" />
              <span>Regenerate All</span>
            </button>
          </div>
        </div>
      )}

      {/* Active Slot Rendered Visual */}
      {itemStatus === "completed" && renderedAssets && (
        <div className="p-5 sm:p-6">
          {renderedAssets.format === "carousel" && (
            <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
              {renderedAssets.slide_urls.map((slideUrl, idx) => (
                <div
                  key={slideUrl}
                  className="overflow-hidden rounded-md border border-slate-200 bg-white"
                >
                  <img
                    src={slideUrl}
                    alt={`Carousel slide ${idx + 1}`}
                    className="aspect-square w-full bg-slate-100 object-cover"
                  />
                  <div className="flex items-center justify-between border-t border-slate-200 px-3 py-2 text-xs">
                    <span className="font-medium text-slate-700">
                      Slide {idx + 1}
                    </span>
                    <a
                      href={downloadUrl(slideUrl)}
                      download={`slide_${idx + 1}.png`}
                      className="font-semibold text-[#1d4ed8] hover:underline"
                    >
                      Download PNG
                    </a>
                  </div>
                </div>
              ))}
            </div>
          )}

          {renderedAssets.format === "poster" && (
            <div className="flex justify-center rounded-md border border-slate-200 bg-slate-100 p-4 sm:p-6">
              <img
                src={renderedAssets.png_url}
                alt="Generated ScamAware poster"
                className="max-h-[620px] w-auto rounded border border-slate-300 bg-white shadow-sm"
              />
            </div>
          )}

          {renderedAssets.format === "reel" && (
            <div className="flex flex-col items-center rounded-md border border-slate-200 bg-slate-100 p-4 sm:p-6">
              <div className="relative flex justify-center">
                {!videoReady && (
                  <div className="absolute inset-0 flex items-center justify-center rounded bg-slate-200/80 text-xs font-medium text-slate-700">
                    Loading video preview...
                  </div>
                )}
                <video
                  ref={videoRef}
                  key={renderedAssets.video_url}
                  controls
                  playsInline
                  preload="auto"
                  onLoadedData={handleVideoLoadedData}
                  src={`${renderedAssets.video_url}#t=0.5`}
                  className="aspect-[9/16] max-h-[560px] w-auto rounded border border-slate-300 bg-slate-900 shadow-sm"
                />
              </div>
              <div className="mt-3 flex flex-wrap items-center justify-center gap-x-4 gap-y-1 text-xs text-slate-600">
                <span>
                  Duration:{" "}
                  <strong className="font-semibold text-slate-900">
                    {renderedAssets.duration_seconds}s
                  </strong>
                </span>
                <span>
                  Voiceover:{" "}
                  <strong className="font-semibold text-slate-900">
                    {renderedAssets.tts_engine}
                  </strong>
                </span>
                <span>Format: 1080×1920 (9:16 MP4)</span>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Structured Copy Drawer */}
      {generated && (
        <details className="border-t border-slate-200 bg-slate-50/70 px-5 py-3 sm:px-6">
          <summary className="cursor-pointer text-xs font-medium text-slate-700 hover:text-slate-900">
            View structured {format} copy &amp; official cyber-safety guidance
          </summary>
          <pre className="mt-2.5 whitespace-pre-wrap break-words font-sans text-xs leading-relaxed text-slate-600">
            {formatCopyText(generated)}
          </pre>
        </details>
      )}
    </section>
  );
}
