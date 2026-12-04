import { useState } from "react";
import {
  AlertOctagon,
  Check,
  Clock,
  Copy,
  Film,
  LayoutGrid,
  Megaphone,
  Shield,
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

export default function ContentPreview({ generated, isLoading }) {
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

  if (isLoading) {
    return (
      <section
        aria-label="Content generation loading"
        className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"
      >
        <div className="animate-pulse space-y-4">
          <div className="h-6 w-52 rounded bg-slate-200" />
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
            <div className="h-32 rounded-xl bg-slate-100" />
            <div className="h-32 rounded-xl bg-slate-100" />
            <div className="h-32 rounded-xl bg-slate-100" />
          </div>
        </div>
      </section>
    );
  }

  if (!generated) {
    return (
      <section
        aria-label="Generated content preview placeholder"
        className="rounded-2xl border border-dashed border-slate-300 bg-white/70 p-8 text-center"
      >
        <LayoutGrid
          className="mx-auto mb-3 h-9 w-9 text-slate-400"
          aria-hidden="true"
        />
        <h3 className="text-base font-semibold text-slate-800">
          Awareness Content Preview
        </h3>
        <p className="mx-auto mt-1 max-w-md text-sm text-slate-500">
          Once analysis completes, select English or Hindi and choose Carousel,
          Poster, or Reel, then click{" "}
          <span className="font-medium text-slate-700">Generate</span>.
        </p>
      </section>
    );
  }

  const { content, format, language, generation_source, fallback_reason } =
    generated;

  return (
    <section
      aria-label="Generated awareness content preview"
      className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-6"
    >
      {/* Header */}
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
              <span>Copy Content</span>
            </>
          )}
        </button>
      </div>

      {generation_source === "rule_based_fallback" && fallback_reason && (
        <div className="mt-4 rounded-xl border border-amber-200 bg-amber-50 px-3.5 py-2.5 text-xs text-amber-900">
          <span className="font-semibold">Fallback template used:</span>{" "}
          {fallback_reason}
        </div>
      )}

      {/* Carousel Preview */}
      {format === "carousel" && (
        <div className="mt-5 grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
          {content.slides.map((slide) => (
            <div
              key={slide.slide_number}
              className="flex flex-col justify-between rounded-xl border border-slate-200 bg-gradient-to-br from-slate-900 to-indigo-950 p-4 text-white shadow-sm"
            >
              <div className="flex items-center justify-between text-xs text-indigo-200">
                <span className="font-semibold">
                  Slide {slide.slide_number}
                </span>
                <span>{slide.text.trim().split(/\s+/).length} words</span>
              </div>
              <p className="my-4 text-base font-semibold leading-snug">
                {slide.text}
              </p>
              <div className="text-[11px] font-medium text-indigo-300">
                {content.branding}
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Poster Preview */}
      {format === "poster" && (
        <div className="mt-5 overflow-hidden rounded-2xl border border-slate-200 bg-slate-900 text-white shadow-sm">
          <div className="border-b border-white/10 bg-gradient-to-r from-rose-600 to-indigo-700 px-6 py-5">
            <p className="text-xs font-semibold uppercase tracking-wider text-rose-100">
              Public Cyber-Safety Alert
            </p>
            <h3 className="mt-1 text-xl font-bold leading-snug sm:text-2xl">
              {content.headline}
            </h3>
          </div>
          <div className="space-y-5 p-6">
            <div>
              <h4 className="text-xs font-semibold uppercase tracking-wider text-amber-300">
                Warning Signs
              </h4>
              <ul className="mt-2.5 space-y-2 text-sm text-slate-100">
                {content.warning_signs.map((sign, idx) => (
                  <li key={idx} className="flex items-start gap-2.5">
                    <AlertOctagon
                      className="mt-0.5 h-4 w-4 shrink-0 text-amber-400"
                      aria-hidden="true"
                    />
                    <span>{sign}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div className="rounded-xl border border-emerald-400/30 bg-emerald-500/15 p-4">
              <h4 className="text-xs font-semibold uppercase tracking-wider text-emerald-300">
                Safe Action
              </h4>
              <p className="mt-1 text-sm font-medium text-white">
                {content.safety_action}
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Reel Script Preview */}
      {format === "reel" && (
        <div className="mt-5 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-indigo-200 bg-indigo-50/70 p-4">
            <div>
              <span className="text-xs font-semibold uppercase tracking-wider text-indigo-700">
                Opening Hook
              </span>
              <p className="mt-1 text-sm font-semibold text-slate-900">
                {content.opening_hook}
              </p>
            </div>
            <span className="inline-flex items-center gap-1.5 rounded-full bg-white px-3 py-1 text-xs font-semibold text-indigo-800 ring-1 ring-indigo-200">
              <Clock className="h-3.5 w-3.5" aria-hidden="true" />
              {content.duration_seconds}s · {content.scenes.length} scenes
            </span>
          </div>

          <div className="space-y-3">
            {content.scenes.map((scene) => (
              <div
                key={scene.scene_number}
                className="rounded-xl border border-slate-200 bg-slate-50/70 p-4"
              >
                <div className="mb-2 flex items-center justify-between">
                  <span className="text-xs font-bold uppercase tracking-wider text-indigo-700">
                    Scene {scene.scene_number}
                  </span>
                  <span className="rounded-md bg-white px-2 py-0.5 text-xs font-medium text-slate-600 ring-1 ring-slate-200">
                    {scene.duration_seconds}s
                  </span>
                </div>
                <div className="grid gap-3 text-sm sm:grid-cols-3">
                  <div>
                    <span className="block text-xs font-semibold text-slate-500">
                      Visual Cue
                    </span>
                    <p className="mt-0.5 text-slate-700">{scene.visual_cue}</p>
                  </div>
                  <div>
                    <span className="block text-xs font-semibold text-slate-500">
                      Voiceover
                    </span>
                    <p className="mt-0.5 text-slate-900">{scene.voiceover}</p>
                  </div>
                  <div>
                    <span className="block text-xs font-semibold text-slate-500">
                      On-Screen Caption
                    </span>
                    <p className="mt-0.5 font-semibold text-indigo-900">
                      {scene.caption}
                    </p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Official Cyber-Safety Guidance & EnfoldAI Footer */}
      <div className="mt-5 flex flex-col justify-between gap-3 rounded-xl border border-slate-200 bg-slate-50 p-4 sm:flex-row sm:items-center">
        <div className="flex items-start gap-2.5">
          <Shield
            className="mt-0.5 h-4 w-4 shrink-0 text-indigo-600"
            aria-hidden="true"
          />
          <div>
            <span className="block text-xs font-semibold uppercase tracking-wider text-slate-500">
              Official Cyber-Safety Guidance
            </span>
            <p className="mt-0.5 text-sm text-slate-800">
              {content.official_guidance}
            </p>
          </div>
        </div>
        <span className="shrink-0 self-start rounded-full bg-slate-900 px-3 py-1 text-xs font-semibold text-white sm:self-center">
          {content.branding}
        </span>
      </div>
    </section>
  );
}
