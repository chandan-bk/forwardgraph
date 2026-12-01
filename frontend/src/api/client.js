const API_BASE = import.meta.env.VITE_API_BASE || "";

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });

  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const errBody = await res.json();
      if (errBody?.detail) {
        message = errBody.detail;
      }
    } catch {
      // ignore non-json error body
    }
    throw new Error(message);
  }
  return res.json();
}

export function fetchNotices() {
  return request("/api/notices");
}

export function fetchGraph(noticeId) {
  return request(`/api/graph/${encodeURIComponent(noticeId)}`);
}

export function fetchVariant(variantId) {
  return request(`/api/variants/${encodeURIComponent(variantId)}`);
}

export function analyzeForward(text) {
  return request("/api/analyze", {
    method: "POST",
    body: JSON.stringify({ text }),
  });
}

export function resetDemoData() {
  return request("/api/reset", {
    method: "POST",
  });
}
