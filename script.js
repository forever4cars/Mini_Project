/**
 * script.js
 * Shared API utilities for Student Stress Predictor frontend.
 * Included by both login.html and index.html.
 */

// ── Backend base URL ─────────────────────────────────────────────────────────
// Change this if Flask runs on a different host/port.
const API_BASE = "http://127.0.0.1:5000";

/**
 * apiFetch(path, options)
 * Wrapper around fetch() that:
 *  - Prepends API_BASE to the path
 *  - Sends JSON body when options.body is an object
 *  - Includes session credentials (cookies) automatically
 *  - Returns the raw Response (caller can call .json() or check .ok)
 *
 * @param {string} path      - API path, e.g. "/predict"
 * @param {object} [options] - { method, body }
 * @returns {Promise<Response>}
 */
async function apiFetch(path, options = {}) {
  const { method = "GET", body } = options;

  const fetchOptions = {
    method,
    credentials: "include",        // Send/receive session cookies
    headers: { "Content-Type": "application/json" }
  };

  if (body && typeof body === "object") {
    fetchOptions.body = JSON.stringify(body);
  }

  try {
    return await fetch(API_BASE + path, fetchOptions);
  } catch (err) {
    // Network error (server not running, CORS block, etc.)
    console.error("apiFetch error:", err);
    // Return a fake Response-like object so callers don't crash
    return {
      ok:   false,
      json: async () => ({ error: "Cannot reach the server. Is Flask running?" })
    };
  }
}
