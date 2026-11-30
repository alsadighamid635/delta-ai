import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import test from "node:test";
import vm from "node:vm";

const workerSource = await readFile(new URL("../public/sw.js", import.meta.url), "utf8");

function createWorker(cacheNames = []) {
  const listeners = new Map();
  const deleted = [];
  const stored = [];
  const caches = {
    keys: async () => [...cacheNames],
    delete: async (name) => { deleted.push(name); return true; },
    open: async () => ({
      addAll: async () => {},
      put: async (...args) => { stored.push(args); }
    }),
    match: async () => null
  };
  const self = {
    location: { origin: "https://delta.test" },
    clients: { claim: async () => {} },
    skipWaiting: async () => {},
    addEventListener: (name, callback) => listeners.set(name, callback)
  };
  vm.runInNewContext(workerSource, {
    self, caches, URL,
    fetch: async () => ({ ok: true, clone() { return this; } }),
    Response: { error: () => ({ ok: false }) }
  });
  return { listeners, deleted, stored };
}

test("activation removes only obsolete Delta AI caches", async () => {
  const worker = createWorker(["another-app-cache", "delta-ai-shell-v0", "delta-ai-shell-v1", "delta-ai-shell-v3", "delta-ai-shell-v4"]);
  let activation;
  worker.listeners.get("activate")({ waitUntil(promise) { activation = promise; } });
  await activation;
  assert.deepEqual(worker.deleted, ["delta-ai-shell-v0", "delta-ai-shell-v1", "delta-ai-shell-v3", "delta-ai-shell-v4"]);
});

test("API, cross-origin, and non-GET requests are never intercepted", () => {
  const worker = createWorker();
  const handler = worker.listeners.get("fetch");
  for (const request of [
    { method: "GET", url: "https://delta.test/api/v1/health", mode: "cors" },
    { method: "GET", url: "https://delta.test/api/v1/terminal/bootstrap?fresh=1", mode: "cors" },
    { method: "GET", url: "https://other.test/assets/app.js", mode: "cors" },
    { method: "POST", url: "https://delta.test/api/v1/chat", mode: "cors" }
  ]) {
    let intercepted = false;
    handler({ request, respondWith() { intercepted = true; } });
    assert.equal(intercepted, false);
  }
});

test("only the public app-root navigation is eligible for offline fallback", () => {
  const worker = createWorker();
  const handler = worker.listeners.get("fetch");

  for (const path of ["/settings", "/account", "/private/report"]) {
    let intercepted = false;
    handler({
      request: { method: "GET", url: `https://delta.test${path}`, mode: "navigate" },
      respondWith() { intercepted = true; }
    });
    assert.equal(intercepted, false, `${path} must remain network-only`);
  }

  let rootIntercepted = false;
  handler({
    request: { method: "GET", url: "https://delta.test/", mode: "navigate" },
    respondWith() { rootIntercepted = true; }
  });
  assert.equal(rootIntercepted, true);
});

test("same-origin static assets use the app cache", () => {
  const worker = createWorker();
  let intercepted = false;
  worker.listeners.get("fetch")({
    request: { method: "GET", url: "https://delta.test/assets/app.js", mode: "cors" },
    respondWith() { intercepted = true; }
  });
  assert.equal(intercepted, true);
});
