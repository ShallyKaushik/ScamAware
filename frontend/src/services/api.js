const ENV_API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || "")
  .trim()
  .replace(/\/+$/, "");

const API_BASE_URL =
  ENV_API_BASE_URL || (import.meta.env.DEV ? "http://localhost:8000" : "");

function getApiBaseUrl() {
  if (!API_BASE_URL) {
    throw new Error(
      "Backend API URL is not configured. Set VITE_API_BASE_URL in your deployment environment and rebuild."
    );
  }
  return API_BASE_URL;
}

async function parseErrorResponse(response) {
  try {
    const data = await response.json();
    if (Array.isArray(data?.errors) && data.errors.length > 0) {
      const details = data.errors
        .map((err) => (err.field ? `${err.field}: ${err.message}` : err.message))
        .join(" | ");
      return data.message ? `${data.message} (${details})` : details;
    }
    if (data?.message) {
      return data.message;
    }
    if (data?.detail) {
      return typeof data.detail === "string"
        ? data.detail
        : JSON.stringify(data.detail);
    }
  } catch {
    // Ignore non-JSON error body
  }
  return `Request failed with status ${response.status}.`;
}

async function postJson(path, body, unreachableMessage) {
  const baseUrl = getApiBaseUrl();
  let response;
  try {
    response = await fetch(`${baseUrl}${path}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
  } catch {
    throw new Error(unreachableMessage);
  }

  if (!response.ok) {
    throw new Error(await parseErrorResponse(response));
  }

  return response.json();
}

function serializeAnalysisPayload(analysis) {
  return {
    scam_category: analysis.scam_category,
    risk_level: analysis.risk_level,
    indicators: analysis.indicators ?? [],
    explanation: analysis.explanation,
    recommended_actions: analysis.recommended_actions ?? [],
  };
}

export async function analyzeScamInput({ inputType, text, url, file }) {
  const baseUrl = getApiBaseUrl();
  const formData = new FormData();
  formData.append("input_type", inputType);

  if (inputType === "text") {
    formData.append("text", text);
  } else if (inputType === "url") {
    formData.append("url", url);
  } else if (inputType === "image" && file) {
    formData.append("file", file);
  }

  let response;
  try {
    response = await fetch(`${baseUrl}/api/analyze`, {
      method: "POST",
      body: formData,
    });
  } catch {
    throw new Error(
      `Unable to reach the ScamAware backend at ${baseUrl}. Please ensure the FastAPI server is running.`
    );
  }

  if (!response.ok) {
    throw new Error(await parseErrorResponse(response));
  }

  return response.json();
}

export async function generateAwarenessContent({ analysis, language, format }) {
  return postJson(
    "/api/generate",
    {
      analysis: serializeAnalysisPayload(analysis),
      language,
      format,
    },
    `Unable to reach the ScamAware backend at ${API_BASE_URL}. Please ensure the FastAPI server is running.`
  );
}

export async function renderVisualAssets({ format, language, content }) {
  return postJson(
    `/api/render/${format}`,
    { language, content },
    `Unable to reach the rendering service at ${API_BASE_URL}. Please ensure the FastAPI server is running.`
  );
}

export async function startBatchGeneration({
  analysis,
  forceRegenerate = false,
}) {
  return postJson(
    "/api/batch/generate",
    {
      analysis: serializeAnalysisPayload(analysis),
      force_regenerate: forceRegenerate,
    },
    `Unable to reach the batch generation service at ${API_BASE_URL}. Please ensure the FastAPI server is running.`
  );
}

export async function getBatchStatus(batchId) {
  const baseUrl = getApiBaseUrl();
  let response;
  try {
    response = await fetch(`${baseUrl}/api/batch/${batchId}`);
  } catch {
    const err = new Error(
      `Lost connection to the ScamAware backend at ${baseUrl}.`
    );
    err.retryable = true;
    throw err;
  }

  if (!response.ok) {
    const err = new Error(await parseErrorResponse(response));
    if (response.status >= 500) {
      err.retryable = true;
    }
    throw err;
  }

  return response.json();
}
