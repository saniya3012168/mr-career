import React, { useEffect, useState } from 'react';
import Editor from '@monaco-editor/react';
import { Play, Send, CheckCircle2, XCircle, Code2 } from 'lucide-react';
import { api } from '../../lib/api';
import { useAuth } from '../../context/AuthContext';
import { runJavaScriptTests, runPythonTests } from '../../lib/codeRunner';
import { Loader } from '../../components/common/UI';

export default function CodingArena() {
  const { toast, refreshMe } = useAuth();
  const [problems, setProblems] = useState([]);
  const [active, setActive] = useState(null);
  const [lang, setLang] = useState('javascript');
  const [code, setCode] = useState('');
  const [results, setResults] = useState(null);
  const [running, setRunning] = useState(false);
  const [loading, setLoading] = useState(true);

  const loadList = () => api('/api/coding/problems').then((d) => {
    setProblems(d.problems || []);
    if (!active && d.problems?.[0]) openProblem(d.problems[0].id);
  }).finally(() => setLoading(false));

  const openProblem = async (pid) => {
    const d = await api(`/api/coding/problems/${pid}`);
    setActive(d.problem);
    setCode(d.problem.starter_code?.[lang] || d.problem.starter_code?.javascript || '');
    setResults(null);
  };

  useEffect(() => { loadList(); }, []);

  const switchLang = (nextLang) => {
    setLang(nextLang);
    if (active) setCode(active.starter_code?.[nextLang] || '');
  };

  const runSample = async () => {
    if (!active) return;
    setRunning(true);
    const runner = lang === 'python' ? runPythonTests : runJavaScriptTests;
    const out = await runner(code, active.function_name || 'solve', active.sample_tests || []);
    setResults({ ...out, mode: 'sample' });
    setRunning(false);
  };

  const submitAll = async () => {
    if (!active) return;
    setRunning(true);
    try {
      const h = await api(`/api/coding/hidden-tests/${active.id}`, { method: 'POST' });
      const runner = lang === 'python' ? runPythonTests : runJavaScriptTests;
      const out = await runner(code, active.function_name || 'solve', h.tests || []);
      const tests = h.tests || [];
      const outputs = {};
      (out.results || []).forEach((r, i) => { if (!r.error) outputs[tests[i].id] = r.actual; });
      const rec = await api('/api/coding/submit', {
        method: 'POST',
        body: { problem_id: active.id, language: lang, code, outputs, runtime_ms: out.runtime_ms || 0 },
      });
      refreshMe();
      setResults({ ...out, mode: 'submit', results: (out.results || []).map((r, i) => ({ ...r, passed: !!rec.graded[tests[i].id] })) });
      toast(
        rec.all_passed
          ? `All ${rec.total}/${rec.total} tests passed! Verified Level 2 unlocked. Score: ${rec.score?.total}/900`
          : `${rec.passed}/${rec.total} tests passed. Check failing cases below.`,
        rec.all_passed ? 'success' : 'info'
      );
      api('/api/coding/problems').then((d) => setProblems(d.problems || []));
    } catch (err) {
      toast(err.message, 'error');
    } finally {
      setRunning(false);
    }
  };

  if (loading) return <Loader />;

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>Coding Arena</h1>
          <p style={{ marginTop: 4 }}>Safe browser-side execution (JS Web Worker + Python Pyodide). Passing all hidden tests grants Verified Level 2.</p>
        </div>
        <select className="select" style={{ width: 'auto' }} value={lang} onChange={(e) => switchLang(e.target.value)}>
          <option value="javascript">JavaScript (Instant Sandbox)</option>
          <option value="python">Python 3 (Pyodide)</option>
        </select>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '230px minmax(0, 1fr)', gap: 16 }}>
        {/* Problem List */}
        <div className="card card-tight" style={{ maxHeight: '76vh', overflowY: 'auto' }}>
          <div className="stat-label mb-2">Challenges ({problems.length})</div>
          <div className="flex-col gap-1">
            {problems.map((p) => (
              <button
                key={p.id}
                onClick={() => openProblem(p.id)}
                className="btn btn-ghost btn-sm"
                style={{
                  justifyContent: 'space-between',
                  textAlign: 'left',
                  whiteSpace: 'normal',
                  background: active?.id === p.id ? '#eff6ff' : 'transparent',
                  color: active?.id === p.id ? '#2563eb' : '#0f172a',
                }}
              >
                <span style={{ display: 'flex', alignItems: 'center', gap: 5 }}>
                  {p.solved ? <CheckCircle2 size={13} color="#059669" /> : <Code2 size={13} />} {p.title}
                </span>
                <span className={`badge ${p.difficulty === 'easy' ? 'badge-emerald' : p.difficulty === 'medium' ? 'badge-amber' : 'badge-crimson'}`}>{p.difficulty}</span>
              </button>
            ))}
          </div>
        </div>

        {/* Workspace */}
        {active && (
          <div className="flex-col gap-3" style={{ minWidth: 0 }}>
            <div className="card">
              <div className="flex justify-between items-center flex-wrap gap-2">
                <h2>{active.title}</h2>
                <div className="flex gap-2">
                  <span className="badge badge-primary">{active.skill_name}</span>
                  <span className="badge badge-neutral">{active.total_tests_count} total tests</span>
                </div>
              </div>
              <p className="mt-2" style={{ color: '#0f172a' }}>{active.statement}</p>
              <div style={{ fontSize: '0.8rem', color: '#64748b', marginTop: 8 }}>Constraints: {active.constraints}</div>
              {active.examples?.[0] && (
                <pre style={{ background: '#f8fafc', border: '1px solid #e3e8f2', padding: 10, borderRadius: 8, fontSize: '0.78rem', marginTop: 10, overflowX: 'auto' }}>
                  Input:  {active.examples[0].input}{'\n'}Output: {active.examples[0].output}
                </pre>
              )}
            </div>

            <div className="card" style={{ padding: 0, overflow: 'hidden' }}>
              <div className="flex justify-between items-center" style={{ padding: '10px 14px', borderBottom: '1px solid #e3e8f2', background: '#f8fafc' }}>
                <span className="mono" style={{ fontSize: '0.8rem', fontWeight: 600 }}>solution.{lang === 'python' ? 'py' : 'js'}</span>
                <div className="flex gap-2">
                  <button className="btn btn-secondary btn-sm" onClick={runSample} disabled={running}><Play size={14} /> Run Sample</button>
                  <button className="btn btn-emerald btn-sm" onClick={submitAll} disabled={running}><Send size={14} /> {running ? 'Running…' : 'Submit All Tests'}</button>
                </div>
              </div>
              <Editor
                height="280px"
                language={lang}
                theme="vs-light"
                value={code}
                onChange={(val) => setCode(val || '')}
                options={{ minimap: { enabled: false }, fontSize: 13.5, scrollBeyondLastLine: false, fontFamily: 'JetBrains Mono, monospace' }}
              />
            </div>

            {results && (
              <div className="card">
                <div className="flex justify-between items-center mb-2">
                  <h3>{results.mode === 'submit' ? 'Submission Test Results' : 'Sample Test Results'}</h3>
                  <span className="mono badge badge-neutral">{results.runtime_ms} ms</span>
                </div>
                {results.error && (
                  <div style={{ background: '#fef2f2', color: '#dc2626', padding: 10, borderRadius: 8, fontSize: '0.84rem', marginBottom: 8 }}>{results.error}</div>
                )}
                <div className="flex-col gap-2">
                  {(results.results || []).map((r) => (
                    <div key={r.idx} className="flex justify-between items-center flex-wrap gap-2" style={{ padding: '8px 10px', borderRadius: 8, background: r.passed ? '#ecfdf5' : '#fef2f2', fontSize: '0.82rem' }}>
                      <span className="flex items-center gap-2 font-mono">
                        {r.passed ? <CheckCircle2 size={15} color="#059669" /> : <XCircle size={15} color="#dc2626" />}
                        <strong>Case #{r.idx} {r.is_hidden ? '(Hidden)' : ''}</strong>
                      </span>
                      <span className="mono" style={{ color: '#475569' }}>
                        {r.error ? r.error : `got ${JSON.stringify(r.actual)} ${r.is_hidden ? '' : `/ expected ${JSON.stringify(r.expected)}`}`}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
