import { useEffect, useRef, useState } from "react";
import { AlertCircle, X } from "lucide-react";

import AnalysisCard from "./components/AnalysisCard.jsx";
import ContentPreview from "./components/ContentPreview.jsx";
import InputPanel from "./components/InputPanel.jsx";
import Navbar from "./components/Navbar.jsx";
import {
  analyzeScamInput,
  getBatchStatus,
  startBatchGeneration,
} from "./services/api.js";

export default function App() {
  const [inputType, setInputType] = useState("text");
  const [text, setText] = useState("");
  const [url, setUrl] = useState("");
  const [file, setFile] = useState(null);

  const [language, setLanguage] = useState("en");
  const [format, setFormat] = useState("carousel");

  const [analysis, setAnalysis] = useState(null);
  const [batchState, setBatchState] = useState(null);

  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [error, setError] = useState(null);

  const activeRunIdRef = useRef(0);
  const pollTimerRef = useRef(null);

  const stopPolling = () => {
    if (pollTimerRef.current) {
      clearTimeout(pollTimerRef.current);
      pollTimerRef.current = null;
    }
  };

  useEffect(() => () => stopPolling(), []);

  const pollBatchUntilDone = (batchId, runId) => {
    let consecutiveFailures = 0;
    const step = async () => {
      if (activeRunIdRef.current !== runId) return;
      try {
        const status = await getBatchStatus(batchId);
        if (activeRunIdRef.current !== runId) return;
        consecutiveFailures = 0;
        setBatchState(status);
        if (status.status === "running") {
          pollTimerRef.current = setTimeout(step, 1000);
        }
      } catch (err) {
        if (activeRunIdRef.current !== runId) return;
        consecutiveFailures += 1;
        if (err?.retryable && consecutiveFailures <= 5) {
          pollTimerRef.current = setTimeout(
            step,
            Math.min(5000, 1200 * consecutiveFailures)
          );
          return;
        }
        setBatchState((prev) =>
          prev && prev.status === "running"
            ? { ...prev, status: "failed" }
            : prev
        );
        setError(err.message || "Failed to fetch batch generation progress.");
      }
    };
    pollTimerRef.current = setTimeout(step, 700);
  };

  const launchBatch = async (analysisResult, forceRegenerate = false) => {
    stopPolling();
    const runId = ++activeRunIdRef.current;

    const initial = await startBatchGeneration({
      analysis: analysisResult,
      forceRegenerate,
    });
    if (activeRunIdRef.current !== runId) return;

    setBatchState(initial);
    if (initial.status === "running") {
      pollBatchUntilDone(initial.batch_id, runId);
    }
  };

  const handleAnalyze = async () => {
    if (isAnalyzing || batchState?.status === "running") return;

    setError(null);
    stopPolling();
    setBatchState(null);
    setIsAnalyzing(true);

    try {
      const result = await analyzeScamInput({ inputType, text, url, file });
      setAnalysis(result);
      setIsAnalyzing(false);
      await launchBatch(result, false);
    } catch (err) {
      setError(err.message || "Failed to analyze the submitted input.");
      setIsAnalyzing(false);
    }
  };

  const handleRegenerate = async () => {
    if (!analysis || isAnalyzing || batchState?.status === "running") return;
    setError(null);
    try {
      await launchBatch(analysis, true);
    } catch (err) {
      setError(err.message || "Failed to regenerate awareness outputs.");
    }
  };

  const isBatchRunning = batchState?.status === "running";

  return (
    <div id="top" className="min-h-screen bg-[#f8fafc] text-slate-900">
      <Navbar />

      <main className="mx-auto max-w-6xl px-4 py-8 sm:px-6 lg:px-8">
        {/* Dashboard Heading */}
        <div className="mb-7 border-b border-slate-200 pb-6">
          <h1 className="text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl">
            Scam Analysis &amp; Public Awareness Studio
          </h1>
          <p className="mt-2 max-w-3xl text-sm leading-relaxed text-slate-600 sm:text-base">
            Evaluate suspicious messages, screenshots, or public scam advisories
            with automatic PII redaction, and generate all English &amp; Hindi
            carousels, posters, and 9:16 awareness reels in one pass.
          </p>
        </div>

        {/* Error Alert */}
        {error && (
          <div
            role="alert"
            className="mb-6 flex items-start justify-between gap-3 rounded-md border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-900"
          >
            <div className="flex items-start gap-2.5">
              <AlertCircle
                className="mt-0.5 h-4 w-4 shrink-0 text-red-700"
                aria-hidden="true"
              />
              <span>{error}</span>
            </div>
            <button
              type="button"
              onClick={() => setError(null)}
              aria-label="Dismiss error message"
              className="rounded p-1 text-red-700 hover:bg-red-100"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
        )}

        {/* Responsive Workspace */}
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
              onRegenerate={handleRegenerate}
              isAnalyzing={isAnalyzing}
              isBatchRunning={isBatchRunning}
              batchState={batchState}
              hasAnalysis={Boolean(analysis)}
            />
          </div>

          <div className="space-y-6 lg:col-span-7">
            <AnalysisCard analysis={analysis} isLoading={isAnalyzing} />
            <ContentPreview
              batchState={batchState}
              format={format}
              language={language}
              onSelectSlot={(nextFormat, nextLang) => {
                setFormat(nextFormat);
                setLanguage(nextLang);
              }}
              onRegenerate={handleRegenerate}
              isAnalyzing={isAnalyzing}
            />
          </div>
        </div>
      </main>
    </div>
  );
}
