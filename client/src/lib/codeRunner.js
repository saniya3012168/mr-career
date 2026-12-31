/**
 * Safe browser-side sandboxed code runner for JavaScript (Web Worker with 5s timeout).
 * Never executes arbitrary user code on the Flask server!
 * Python execution uses Pyodide CDN lazily when requested.
 */

export function runJavaScriptTests(code, fnName, testCases, timeoutMs = 4500) {
  return new Promise((resolve) => {
    const start = performance.now();
    const workerSrc = `
      self.onmessage = (e) => {
        const { code, fnName, tests } = e.data;
        const logs = [];
        const fakeConsole = { log: (...args) => logs.push(args.map(a => typeof a === 'object' ? JSON.stringify(a) : String(a)).join(' ')) };
        try {
          const factory = new Function('console', code + '\\nreturn typeof ' + fnName + ' === "function" ? ' + fnName + ' : null;');
          const fn = factory(fakeConsole);
          if (!fn) {
            self.postMessage({ error: 'Function "' + fnName + '(data)" was not found.', logs });
            return;
          }
          const results = tests.map((t, idx) => {
            try {
              const out = fn(JSON.parse(JSON.stringify(t.input)));
              const ok = JSON.stringify(out) === JSON.stringify(t.expected_output);
              return { idx: idx + 1, passed: ok, actual: out, expected: t.is_hidden ? '[hidden]' : t.expected_output, input: t.is_hidden ? '[hidden]' : t.input, is_hidden: !!t.is_hidden };
            } catch (err) {
              return { idx: idx + 1, passed: false, error: String(err.message || err), is_hidden: !!t.is_hidden };
            }
          });
          self.postMessage({ results, logs });
        } catch (err) {
          self.postMessage({ error: String(err.message || err), logs });
        }
      };
    `;
    const blob = new Blob([workerSrc], { type: 'application/javascript' });
    const url = URL.createObjectURL(blob);
    const worker = new Worker(url);

    const timer = setTimeout(() => {
      worker.terminate();
      URL.revokeObjectURL(url);
      resolve({
        error: 'Time Limit Exceeded (possible infinite loop > 4.5s). Check your loop conditions.',
        results: [],
        logs: [],
        runtime_ms: timeoutMs,
      });
    }, timeoutMs);

    worker.onmessage = (e) => {
      clearTimeout(timer);
      worker.terminate();
      URL.revokeObjectURL(url);
      resolve({
        ...e.data,
        runtime_ms: Math.max(1, Math.round(performance.now() - start)),
      });
    };
    worker.onerror = (err) => {
      clearTimeout(timer);
      worker.terminate();
      URL.revokeObjectURL(url);
      resolve({ error: err.message || 'Runtime error in code.', results: [], logs: [], runtime_ms: 0 });
    };
    worker.postMessage({ code, fnName, tests: testCases });
  });
}

let pyodidePromise = null;
async function loadPyodideIfNeeded() {
  if (window.pyodideInstance) return window.pyodideInstance;
  if (!pyodidePromise) {
    pyodidePromise = new Promise((resolve, reject) => {
      const s = document.createElement('script');
      s.src = 'https://cdn.jsdelivr.net/pyodide/v0.26.4/full/pyodide.js';
      s.onload = async () => {
        try {
          window.pyodideInstance = await window.loadPyodide();
          resolve(window.pyodideInstance);
        } catch (e) { reject(e); }
      };
      s.onerror = () => reject(new Error('Could not load Pyodide Python runtime (check network). Switch language to JavaScript for instant offline execution!'));
      document.head.appendChild(s);
    });
  }
  return pyodidePromise;
}

export async function runPythonTests(code, fnName, testCases) {
  const start = performance.now();
  try {
    const py = await loadPyodideIfNeeded();
    py.globals.set('_USER_CODE', code);
    py.globals.set('_FN_NAME', fnName);
    py.globals.set('_TESTS_JSON', JSON.stringify(testCases));
    const script = `
import json, io, contextlib
ns = {}
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    exec(_USER_CODE, ns)
fn = ns.get(_FN_NAME)
if not callable(fn):
    raise ValueError(f"Function {_FN_NAME}(data) not found.")
tests = json.loads(_TESTS_JSON)
out = []
for i, t in enumerate(tests):
    try:
        res = fn(t['input'])
        ok = json.dumps(res, sort_keys=True) == json.dumps(t['expected_output'], sort_keys=True)
        out.append({"idx": i+1, "passed": ok, "actual": res, "expected": "[hidden]" if t.get("is_hidden") else t["expected_output"], "input": "[hidden]" if t.get("is_hidden") else t["input"], "is_hidden": bool(t.get("is_hidden"))})
    except Exception as ex:
        out.append({"idx": i+1, "passed": False, "error": str(ex), "is_hidden": bool(t.get("is_hidden"))})
json.dumps({"results": out, "logs": [buf.getvalue()] if buf.getvalue() else []})
`;
    const raw = await py.runPythonAsync(script);
    const parsed = JSON.parse(raw);
    return { ...parsed, runtime_ms: Math.max(1, Math.round(performance.now() - start)) };
  } catch (err) {
    return { error: String(err.message || err), results: [], logs: [], runtime_ms: Math.max(1, Math.round(performance.now() - start)) };
  }
}
