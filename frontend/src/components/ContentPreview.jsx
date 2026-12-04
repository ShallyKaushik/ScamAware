import { useState } from "react";
import {
  Check,
  Copy,
  Download,
  FileText,
  Film,
  Image as ImageIcon,
  LayoutGrid,
  Loader2,
  Megaphone,
  RefreshCw,
} from "lucide-react";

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

export default function ContentPreview({
  generated,
  renderedAssets,
  isGeneratingContent,
  isRenderingVisuals,
  renderStatusMessage,
  renderError,
  onRetryRender,
}) {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    if (!generated) return;
    try {
      await navigator.clipboard.writeText(formatCopyText(generated));
      setCopied(true);
      setTimeout(() => setCopied(false), 1800);
    } catch {
      // Clipboard may be unavailable in restricted contexts
    }
  };

  if (isGeneratingContent) {
    return (
      <section
        aria-label="Content generation loading"
        className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"
      >
        <div className="flex items-center gap-3 text-sm font-medium text-indigo-700">
          <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
          <span>{renderStatusMessage || "Generating multilingual content..."}</span>
        </div>
        <div className="mt-4 animate-pulse space-y-4">
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
            <div className="aspect-square rounded-xl bg-slate-100" />
            <div className="aspect-square rounded-xl bg-slate-100" />
            <div className="aspect-square rounded-xl bg-slate-100" />
          </div>
        </div>
      </section>
    );
  }

  if (!generated) {
    return (
      <section
        aria-label="Generated visual preview placeholder"
        className="rounded-2xl border border-dashed border-slate-300 bg-white/70 p-8 text-center"
      >
        <LayoutGrid
          className="mx-auto mb-3 h-9 w-9 text-slate-400"
          aria-hidden="true"
        />
        <h3 className="text-base font-semibold text-slate-800">
          Generated Visual Preview
        </h3>
        <p className="mx-auto mt-1 max-w-md text-sm text-slate-500">
          Once analysis completes, pick English or Hindi and choose Carousel
          (PNG + ZIP), Poster (PNG + A4 PDF), or Reel (9:16 MP4 with voiceover),
          then click <span className="font-medium text-slate-700">Generate</span>.
        </p>
      </section>
    );
  }

  const { content, format, language, generation_source, fallback_reason } =
    generated;

  return (
    <section
      aria-label="Generated awareness visuals"
      className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-6"
    >
      {/* Header & Download Actions */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-4">
        <div className="flex flex-wrap items-center gap-2">
          <span className="inline-flex items-center gap-1.5 rounded-full bg-indigo-50 px-3 py-1 text-xs font-semibold capitalize text-indigo-800 ring-1 ring-inset ring-indigo-200">
            {format === "carousel" && <LayoutGrid className="h-3.5 w-3.5" />}
            {format === "poster" && <Megaphone className="h-3.5 w-3.5" />}
            {format === "reel" && <Film className="h-3.5 w-3.5" />}
            {format}
          </span>
          <span className="rounded-full border border-slate-200 bg-slate-50 px-2.5 py-1 text-xs font-medium text-slate-700">
            {language === "hi" ? "Hindi (हिन्दी)" : "English"}
          </span>
          <span className="rounded-full border border-slate-200 bg-slate-50 px-2.5 py-1 text-xs font-medium text-slate-600">
            {generation_source === "gemini"
              ? "Gemini AI"
              : "Rule-Based Fallback"}
          </span>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {renderedAssets?.format === "carousel" && (
            <a
              href={downloadUrl(renderedAssets.zip_url)}
              download="carousel_slides.zip"
              className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white shadow-sm transition hover:bg-indigo-700"
            >
              <Download className="h-3.5 w-3.5" />
              <span>Download ZIP</span>
            </a>
          )}

          {renderedAssets?.format === "poster" && (
            <>
              <a
                href={downloadUrl(renderedAssets.png_url)}
                download="poster.png"
                className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white shadow-sm transition hover:bg-indigo-700"
              >
                <ImageIcon className="h-3.5 w-3.5" />
                <span>Download PNG</span>
              </a>
              <a
                href={downloadUrl(renderedAssets.pdf_url)}
                download="poster.pdf"
                className="inline-flex items-center gap-1.5 rounded-lg bg-slate-900 px-3 py-1.5 text-xs font-semibold text-white shadow-sm transition hover:bg-slate-800"
              >
                <FileText className="h-3.5 w-3.5" />
                <span>Download A4 PDF</span>
              </a>
            </>
          )}

          {renderedAssets?.format === "reel" && (
            <a
              href={downloadUrl(renderedAssets.video_url)}
              download="reel.mp4"
              className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white shadow-sm transition hover:bg-indigo-700"
            >
              <Download className="h-3.5 w-3.5" />
              <span>Download MP4</span>
            </a>
          )}

          <button
            type="button"
            onClick={handleCopy}
            className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 transition hover:bg-slate-50 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-600"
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
        </div>
      </div>

      {generation_source === "rule_based_fallback" && fallback_reason && (
        <div className="mt-4 rounded-xl border border-amber-200 bg-amber-50 px-3.5 py-2.5 text-xs text-amber-900">
          <span className="font-semibold">Fallback template used:</span>{" "}
          {fallback_reason}
        </div>
      )}

      {/* Visual Rendering Progress */}
      {isRenderingVisuals && (
        <div className="mt-5 rounded-xl border border-indigo-200 bg-indigo-50/70 p-4">
          <div className="flex items-center gap-3 text-sm font-medium text-indigo-900">
            <Loader2 className="h-4 w-4 animate-spin text-indigo-600" />
            <span>
              {renderStatusMessage || "Rendering downloadable visual assets..."}
            </span>
          </div>
          <div className="mt-3 h-2 w-full overflow-hidden rounded-full bg-indigo-100">
            <div className="h-full w-2/3 animate-pulse rounded-full bg-indigo-600" />
          </div>
        </div>
      )}

      {/* Render Error with Retry */}
      {renderError && !isRenderingVisuals && (
        <div
          role="alert"
          className="mt-5 flex flex-wrap items-center justify-between gap-3 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-xs text-red-900"
        >
          <span>
            <strong className="font-semibold">Visual render failed:</strong>{" "}
            {renderError}
          </span>
          <button
            type="button"
            onClick={onRetryRender}
            className="inline-flex items-center gap-1.5 rounded-lg border border-red-300 bg-white px-2.5 py-1 font-semibold text-red-800 hover:bg-red-100"
          >
            <RefreshCw className="h-3 w-3" />
            <span>Retry Render</span>
          </button>
        </div>
      )}

      {/* Actual Rendered Visuals */}
      {!isRenderingVisuals && renderedAssets && (
        <div className="mt-5">
          {renderedAssets.format === "carousel" && (
            <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
              {renderedAssets.slide_urls.map((slideUrl, idx) => (
                <div
                  key={slideUrl}
                  className="group overflow-hidden rounded-xl border border-slate-200 bg-slate-900 shadow-sm"
                >
                  <img
                    src={slideUrl}
                    alt={`Carousel slide ${idx + 1}`}
                    className="aspect-square w-full object-cover"
                  />
                  <div className="flex items-center justify-between bg-white px-3 py-2 text-xs">
                    <span className="font-semibold text-slate-700">
                      Slide {idx + 1}
                    </span>
                    <a
                      href={downloadUrl(slideUrl)}
                      download={`slide_${idx + 1}.png`}
                      className="font-semibold text-indigo-600 hover:text-indigo-700"
                    >
                      PNG
                    </a>
                  </div>
                </div>
              ))}
            </div>
          )}

          {renderedAssets.format === "poster" && (
            <div className="flex justify-center rounded-2xl border border-slate-200 bg-slate-100 p-4">
              <img
                src={renderedAssets.png_url}
                alt="Generated ScamAware poster"
                className="max-h-[620px] w-auto rounded-xl border border-slate-200 bg-white shadow-md"
              />
            </div>
          )}

          {renderedAssets.format === "reel" && (
            <div className="flex flex-col items-center rounded-2xl border border-slate-200 bg-slate-950 p-4 text-white">
              <video
                controls
                playsInline
                src={renderedAssets.video_url}
                className="max-h-[580px] w-auto rounded-xl bg-black shadow-lg"
              />
              <div className="mt-3 flex flex-wrap items-center justify-center gap-3 text-xs text-slate-300">
                <span>
                  Duration:{" "}
                  <strong className="text-white">
                    {renderedAssets.duration_seconds}s
                  </strong>
                </span>
                <span>•</span>
                <span>
                  TTS:{" "}
                  <strong className="text-white">
                    {renderedAssets.tts_engine}
                  </strong>
                </span>
                <span>•</span>
                <span>Vertical 9:16 (1080×1920 MP4)</span>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Collapsible Structured Script / Source Details */}
      <details className="mt-5 rounded-xl border border-slate-200 bg-slate-50 px-4 py-3">
        <summary className="cursor-pointer text-xs font-semibold text-slate-700">
          View structured {format} copy &amp; guidance
        </summary>
        <pre className="mt-3 whitespace-pre-wrap break-words font-sans text-xs leading-relaxed text-slate-700">
          {formatCopyText(generated)}
        </pre>
      </details>
    </section>
  );
}
