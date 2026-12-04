import { useEffect, useState } from "react";
import { AlertCircle, X } from "lucide-react";

import AnalysisCard from "./components/AnalysisCard.jsx";
import ContentPreview from "./components/ContentPreview.jsx";
import InputPanel from "./components/InputPanel.jsx";
import Navbar from "./components/Navbar.jsx";
import {
  analyzeScamInput,
  checkBackendHealth,
  generateAwarenessContent,
  renderVisualAssets,
} from "./services/api.js";

const RENDER_STATUS_LABELS = {
  carousel: "Rendering PNG slides & ZIP archive...",
  poster: "Rendering high-contrast PNG & A4 PDF poster...",
  reel: "Synthesizing voiceover & encoding 9:16 MP4 reel...",
};

export default function App() {
  const [backendOnline, setBackendOnline] = useState(null);

  const [inputType, setInputType] = useState("text");
  const [text, setText] = useState("");
  const [url, setUrl] = useState("");
  const [file, setFile] = useState(null);

  const [language, setLanguage] = useState("en");
  const [format, setFormat] = useState("carousel");

  const [analysis, setAnalysis] = useState(null);
  const [generated, setGenerated] = useState(null);
  const [renderedAssets, setRenderedAssets] = useState(null);

  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [isGeneratingContent, setIsGeneratingContent] = useState(false);
  const [isRenderingVisuals, setIsRenderingVisuals] = useState(false);
  const [renderStatusMessage, setRenderStatusMessage] = useState("");
  const [error, setError] = useState(null);
  const [renderError, setRenderError] = useState(null);

  useEffect(() => {
    let active = true;
    checkBackendHealth().then((online) => {
      if (active) setBackendOnline(online);
    });
    return () => {
      active = false;
    };
  }, []);

  const handleAnalyze = async () => {
    setError(null);
    setRenderError(null);
    setIsAnalyzing(true);
    setGenerated(null);
    setRenderedAssets(null);

    try {
      const result = await analyzeScamInput({ inputType, text, url, file });
      setAnalysis(result);
      setBackendOnline(true);
    } catch (err) {
      setError(err.message || "Failed to analyze the submitted input.");
    } finally {
      setIsAnalyzing(false);
    }
  };

  const runVisualRender = async (generatedResult) => {
    setRenderError(null);
    setIsRenderingVisuals(true);
    setRenderStatusMessage(
      RENDER_STATUS_LABELS[generatedResult.format] ||
        "Rendering downloadable visuals..."
    );

    try {
      const assets = await renderVisualAssets({
        format: generatedResult.format,
        language: generatedResult.language,
        content: generatedResult.content,
      });
      setRenderedAssets(assets);
    } catch (err) {
      setRenderError(err.message || "Failed to render visual files.");
    } finally {
      setIsRenderingVisuals(false);
      setRenderStatusMessage("");
    }
  };

  const handleGenerate = async () => {
    if (!analysis) {
      setError("Please analyze an input first before generating awareness content.");
      return;
    }

    setError(null);
    setRenderError(null);
    setRenderedAssets(null);
    setIsGeneratingContent(true);
    setRenderStatusMessage("Generating multilingual awareness content...");

    try {
      const result = await generateAwarenessContent({
        analysis,
        language,
        format,
      });
      setGenerated(result);
      setBackendOnline(true);
      setIsGeneratingContent(false);
      await runVisualRender(result);
    } catch (err) {
      setError(err.message || "Failed to generate awareness content.");
      setIsGeneratingContent(false);
      setRenderStatusMessage("");
    }
  };

  const isBusyGenerating = isGeneratingContent || isRenderingVisuals;

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <Navbar backendOnline={backendOnline} />

      <main className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
        {/* Dashboard Header */}
        <div className="mb-8">
          <h1 className="text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl">
            Scam Analysis &amp; Awareness Dashboard
          </h1>
          <p className="mt-2 max-w-2xl text-sm text-slate-600 sm:text-base">
            Inspect suspicious messages, screenshots, or public advisories with
            automatic privacy masking, then generate downloadable English or
            Hindi carousels, posters, and 9:16 reels.
          </p>
        </div>

        {/* Error Banner */}
        {error && (
          <div
            role="alert"
            className="mb-6 flex items-start justify-between gap-3 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-900"
          >
            <div className="flex items-start gap-2.5">
              <AlertCircle
                className="mt-0.5 h-4 w-4 shrink-0 text-red-600"
                aria-hidden="true"
              />
              <span>{error}</span>
            </div>
            <button
              type="button"
              onClick={() => setError(null)}
              aria-label="Dismiss error message"
              className="rounded-lg p-1 text-red-700 hover:bg-red-100"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
        )}

        {/* Main Dashboard Grid */}
        <div className="grid items-start gap-6 lg:grid-cols-12">
          <div className="lg:col-span-5">
            <InputPanel
              inputType={inputType}
              onInputTypeChange={(type) => {
                setInputType(type);
                setError(null);
              }}
              text={text}
              onTextChange={setText}
              url={url}
              onUrlChange={setUrl}
              file={file}
              onFileChange={setFile}
              language={language}
              onLanguageChange={setLanguage}
              format={format}
              onFormatChange={setFormat}
              onAnalyze={handleAnalyze}
              onGenerate={handleGenerate}
              isAnalyzing={isAnalyzing}
              isGenerating={isBusyGenerating}
              generationStatus={renderStatusMessage}
              hasAnalysis={Boolean(analysis)}
            />
          </div>

          <div className="space-y-6 lg:col-span-7">
            <AnalysisCard analysis={analysis} isLoading={isAnalyzing} />
            <ContentPreview
              generated={generated}
              renderedAssets={renderedAssets}
              isGeneratingContent={isGeneratingContent}
              isRenderingVisuals={isRenderingVisuals}
              renderStatusMessage={renderStatusMessage}
              renderError={renderError}
              onRetryRender={() => generated && runVisualRender(generated)}
            />
          </div>
        </div>
      </main>
    </div>
  );
}
