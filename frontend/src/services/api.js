const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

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

export async function checkBackendHealth() {
  try {
    const response = await fetch(`${API_BASE_URL}/`);
    return response.ok;
  } catch {
    return false;
  }
}

export async function analyzeScamInput({ inputType, text, url, file }) {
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
    response = await fetch(`${API_BASE_URL}/api/analyze`, {
      method: "POST",
      body: formData,
    });
  } catch {
    throw new Error(
      `Unable to reach the ScamAware backend at ${API_BASE_URL}. Please ensure the FastAPI server is running.`
    );
  }

  if (!response.ok) {
    throw new Error(await parseErrorResponse(response));
  }

  return response.json();
}

export async function generateAwarenessContent({ analysis, language, format }) {
  const payload = {
    analysis: {
      scam_category: analysis.scam_category,
      risk_level: analysis.risk_level,
      indicators: analysis.indicators ?? [],
      explanation: analysis.explanation,
      recommended_actions: analysis.recommended_actions ?? [],
    },
    language,
    format,
  };

  let response;
  try {
    response = await fetch(`${API_BASE_URL}/api/generate`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    });
  } catch {
    throw new Error(
      `Unable to reach the ScamAware backend at ${API_BASE_URL}. Please ensure the FastAPI server is running.`
    );
  }

  if (!response.ok) {
    throw new Error(await parseErrorResponse(response));
  }

  return response.json();
}

export async function renderVisualAssets({ format, language, content }) {
  let response;
  try {
    response = await fetch(`${API_BASE_URL}/api/render/${format}`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ language, content }),
    });
  } catch {
    throw new Error(
      `Unable to reach the rendering service at ${API_BASE_URL}. Please ensure the FastAPI server is running.`
    );
  }

  if (!response.ok) {
    throw new Error(await parseErrorResponse(response));
  }

  return response.json();
}
