import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  ResponsiveContainer, LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid,
} from 'recharts';
import { Flame, TrendingUp, TrendingDown, Trophy, FileSearch, CheckCircle2, Play, RotateCcw } from 'lucide-react';
import { api } from '../../lib/api';
import { useAuth } from '../../context/AuthContext';
import { Loader } from '../../components/common/UI';

// F10: Resume vs Job Description Heatmap
export function HeatmapPage() {
  const { toast } = useAuth();
  const [jd, setJd] = useState('We are seeking a Backend Developer proficient in Python, Flask, REST APIs, SQL, PostgreSQL, Docker, Redis, Git, and System Design. Exposure to AWS and CI/CD is a strong plus.');
  const [res, setRes] = useState(null);
  const [busy, setBusy] = useState(false);

  const analyze = async () => {
    setBusy(true);
    try {
      const d = await api('/api/heatmap', { method: 'POST', body: { job_description: jd } });
      setRes(d);
    } catch (err) {
      toast(err.message, 'error');
    } finally {
      setBusy(false);
    }
  };

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>Resume vs Job Description Heatmap</h1>
          <p style={{ marginTop: 4 }}>Line-by-line green/amber/red skill alignment check against any live JD.</p>
        </div>
      </div>
      <div className="card mb-4 flex-col gap-3">
        <div className="field">
          <label>Paste Target Job Description</label>
          <textarea className="textarea" style={{ minHeight: 130 }} value={jd} onChange={(e) => setJd(e.target.value)} />
        </div>
        <button className="btn btn-primary" style={{ alignSelf: 'flex-start' }} onClick={analyze} disabled={busy}>
          <FileSearch size={15} /> {busy ? 'Scanning…' : 'Generate Heatmap'}
        </button>
      </div>

      {res && (
        <div className="grid grid-main-side">
          <div className="card">
            <h3 className="mb-3">Annotated Resume Lines</h3>
            <div className="flex-col gap-2">
              {res.lines.map((l, i) => (
                <div
                  key={i}
                  style={{
                    padding: '8px 12px', borderRadius: 8, fontSize: '0.86rem',
                    background: l.status === 'green' ? '#ecfdf5' : l.status === 'amber' ? '#fffbeb' : '#f8fafc',
                    borderLeft: `4px solid ${l.status === 'green' ? '#059669' : l.status === 'amber' ? '#d97706' : '#cbd5e1'}`,
                  }}
                >
                  {l.text}
                </div>
              ))}
            </div>
          </div>
          <div className="card flex-col gap-3">
            <div>
              <div className="stat-label">JD Skill Match</div>
              <div className="stat-value mono" style={{ color: res.match_pct >= 70 ? '#059669' : '#2563eb' }}>{res.match_pct}%</div>
            </div>
            <div>
              <div className="stat-label" style={{ color: '#059669', marginBottom: 6 }}>Matched ({res.matched_skills.length})</div>
              <div className="flex flex-wrap gap-1">{res.matched_skills.map((s) => <span key={s} className="badge badge-emerald">{s}</span>)}</div>
            </div>
            <div>
              <div className="stat-label" style={{ color: '#dc2626', marginBottom: 6 }}>Missing Required ({res.missing_skills.length})</div>
              <div className="flex flex-wrap gap-1">{res.missing_skills.map((s) => <span key={s} className="badge badge-crimson">{s}</span>)}</div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

// F11 & F12: Future Simulator + Skill Decay & Market Pulse
export function SimulatorAndPulse() {
  const [sim, setSim] = useState(null);
  const [pulse, setPulse] = useState(null);

  useEffect(() => {
    Promise.all([api('/api/simulator'), api('/api/market-pulse')]).then(([s, p]) => { setSim(s); setPulse(p); });
  }, []);

  if (!sim || !pulse) return <Loader />;

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>Career Future Simulator &amp; Market Pulse</h1>
          <p style={{ marginTop: 4 }}>6-month score projection as you close gaps, plus freshness &amp; hiring demand trends.</p>
        </div>
      </div>

      <div className="card mb-4">
        <div className="flex justify-between items-center mb-3 flex-wrap gap-2">
          <h3>6-Month Skill Score Projection — {sim.occupation?.title}</h3>
          <span className="badge badge-primary mono">Current: {sim.current_score} / 900</span>
        </div>
        <div style={{ width: '100%', height: 240 }}>
          <ResponsiveContainer>
            <LineChart data={sim.timeline}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" vertical={false} />
              <XAxis dataKey="month" />
              <YAxis domain={[0, 900]} />
              <Tooltip />
              <Line type="monotone" dataKey="score" stroke="#2563eb" strokeWidth={3} dot={{ r: 5 }} />
            </LineChart>
          </ResponsiveContainer>
        </div>
        <div className="grid grid-3 mt-4">
          {sim.timeline.slice(1, 4).map((t) => (
            <div key={t.month} className="card card-tight" style={{ background: '#f8fafc' }}>
              <div className="flex justify-between items-center"><strong>{t.month}</strong><span className="mono badge badge-emerald">{t.score}/900</span></div>
              <div style={{ fontSize: '0.8rem', color: '#334155', marginTop: 4 }}>Close: <strong>{t.skill_closed}</strong></div>
              <div style={{ fontSize: '0.75rem', color: '#64748b', marginTop: 2 }}>{t.unlocked_jobs} jobs unlocked (65%+ match)</div>
            </div>
          ))}
        </div>
      </div>

      <div className="grid grid-2">
        <div className="card">
          <h3 className="mb-3">My Skill Freshness (Skill Decay F12)</h3>
          <div className="flex-col gap-2">
            {pulse.my_skills_pulse.map((sk) => (
              <div key={sk.skill_id} style={{ padding: '8px 10px', borderRadius: 9, background: '#f8fafc', border: '1px solid #eef2f7' }}>
                <div className="flex justify-between items-center">
                  <strong>{sk.name}</strong>
                  <span className={`badge ${sk.trend === 'up' ? 'badge-emerald' : sk.trend === 'down' ? 'badge-crimson' : 'badge-neutral'}`}>
                    {sk.trend === 'up' ? <TrendingUp size={11} /> : sk.trend === 'down' ? <TrendingDown size={11} /> : null} {sk.demand_change_pct > 0 ? '+' : ''}{sk.demand_change_pct}% demand
                  </span>
                </div>
                <div className="flex items-center gap-2 mt-2">
                  <div className="progress-track" style={{ flex: 1 }}>
                    <div className="progress-fill" style={{ width: `${sk.freshness_pct}%`, background: sk.freshness_pct >= 75 ? '#059669' : '#d97706' }} />
                  </div>
                  <span className="mono" style={{ fontSize: '0.74rem', color: '#64748b' }}>{sk.freshness_pct}% fresh</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="card">
          <h3 className="mb-3">Fastest Rising Skills in India Market</h3>
          <div className="flex-col gap-2">
            {pulse.trending_market.map((m) => (
              <div key={m.skill_id} className="flex justify-between items-center" style={{ padding: '8px 10px', borderRadius: 9, background: '#f8fafc' }}>
                <span style={{ fontWeight: 600 }}>{m.name}</span>
                <div className="flex items-center gap-2">
                  <span style={{ fontSize: '0.76rem', color: '#64748b' }}>{m.job_count} jobs</span>
                  <span className="mono badge badge-emerald">+{m.growth_pct}%</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

// F13: Daily Challenge, Streaks, Badges & Leaderboard
export function DailyAndBadges() {
  const { toast, refreshMe } = useAuth();
  const [daily, setDaily] = useState(null);
  const [lb, setLb] = useState(null);
  const [picked, setPicked] = useState(null);
  const [mcqRes, setMcqRes] = useState(null);

  const load = () => Promise.all([api('/api/challenge/daily'), api('/api/leaderboard')]).then(([d, l]) => { setDaily(d); setLb(l); });
  useEffect(() => { load(); }, []);

  const submitMcq = async () => {
    if (picked === null || !daily?.mcq) return;
    const r = await api('/api/challenge/complete-mcq', { method: 'POST', body: { question_id: daily.mcq.id, chosen_index: picked } });
    setMcqRes(r);
    refreshMe();
    toast(r.correct ? 'Correct! Daily streak updated.' : 'Not quite—check the explanation!', r.correct ? 'success' : 'info');
    load();
  };

  if (!daily || !lb) return <Loader />;

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>Daily Challenge, Streaks &amp; Leaderboard</h1>
          <p style={{ marginTop: 4 }}>5-minute daily habit keeping your career momentum sharp.</p>
        </div>
        <span className="badge badge-amber" style={{ padding: '8px 14px', fontSize: '0.88rem' }}>
          <Flame size={16} /> {daily.streak?.current_streak || 0} Day Streak (Best: {daily.streak?.best_streak || 0})
        </span>
      </div>

      <div className="grid grid-main-side mb-4">
        <div className="card flex-col gap-3">
          <div className="flex justify-between items-center">
            <h3>Today's MCQ ({daily.mcq?.skill_name})</h3>
            {daily.completed?.mcq && <span className="badge badge-emerald"><CheckCircle2 size={12} /> Completed</span>}
          </div>
          <p style={{ fontWeight: 600, color: '#0f172a' }}>{daily.mcq?.question}</p>
          <div className="flex-col gap-2">
            {(daily.mcq?.options || []).map((opt, idx) => (
              <button
                key={idx}
                type="button"
                className="card card-tight"
                style={{
                  textAlign: 'left', cursor: 'pointer',
                  borderColor: picked === idx ? '#2563eb' : '#e3e8f2',
                  background: picked === idx ? '#eff6ff' : '#fff',
                }}
                onClick={() => setPicked(idx)}
              >
                {opt}
              </button>
            ))}
          </div>
          <button className="btn btn-primary" style={{ alignSelf: 'flex-start' }} onClick={submitMcq} disabled={picked === null}>
            Check Answer
          </button>
          {mcqRes && (
            <div style={{ padding: 10, borderRadius: 8, background: mcqRes.correct ? '#ecfdf5' : '#fef2f2', fontSize: '0.84rem' }}>
              <strong>{mcqRes.correct ? 'Correct! ' : 'Try again tomorrow. '}</strong>{mcqRes.explanation}
            </div>
          )}
          {daily.problem && (
            <div style={{ marginTop: 10, paddingTop: 12, borderTop: '1px solid #eef2f7', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div><strong>Daily Coding Pick:</strong> {daily.problem.title} <span className="badge badge-neutral">{daily.problem.difficulty}</span></div>
              <Link to="/coding" className="btn btn-secondary btn-sm">Solve in Arena</Link>
            </div>
          )}
        </div>

        <div className="card">
          <h3 className="mb-3 flex items-center gap-2"><Trophy size={18} color="#d97706" /> Opt-In Leaderboard</h3>
          <div className="flex-col gap-2">
            {lb.leaderboard.map((row, idx) => (
              <div key={idx} className="flex justify-between items-center" style={{ padding: '8px 10px', borderRadius: 9, background: row.is_me ? '#eff6ff' : '#f8fafc', border: row.is_me ? '1px solid #2563eb' : '1px solid transparent' }}>
                <div className="flex items-center gap-2">
                  <span className="mono" style={{ fontWeight: 800, width: 20, color: idx === 0 ? '#d97706' : '#64748b' }}>#{idx + 1}</span>
                  <strong>{row.display_name}{row.is_me ? ' (You)' : ''}</strong>
                </div>
                <span className="mono badge badge-primary">{row.score}/900</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="card">
        <h3 className="mb-3">Achievement Badges</h3>
        <div className="grid grid-4">
          {lb.badges.map((b) => (
            <div key={b.id} className="card card-tight" style={{ background: b.earned_at ? '#fffbeb' : '#f8fafc', opacity: b.earned_at ? 1 : 0.65, borderColor: b.earned_at ? '#fcd34d' : '#e3e8f2' }}>
              <div className="flex justify-between items-center">
                <strong style={{ fontSize: '0.88rem' }}>{b.name}</strong>
                {b.earned_at && <CheckCircle2 size={14} color="#059669" />}
              </div>
              <div style={{ fontSize: '0.76rem', color: '#64748b', marginTop: 4 }}>{b.rule}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

// F15: Day-in-the-Life Task Simulations
export function SimulationPage() {
  const [sims, setSims] = useState([]);
  const [active, setActive] = useState(null);
  const [step, setStep] = useState(0);
  const [score, setScore] = useState(0);
  const [feedback, setFeedback] = useState(null);
  const [done, setDone] = useState(false);

  useEffect(() => {
    api('/api/simulations').then((d) => setSims(d.simulations || []));
  }, []);

  const choose = (opt) => {
    setScore((s) => s + opt.score);
    setFeedback(opt);
  };

  const next = () => {
    setFeedback(null);
    if (step + 1 >= active.scenarios.length) setDone(true);
    else setStep(step + 1);
  };

  if (active) {
    const sc = active.scenarios[step];
    return (
      <div style={{ maxWidth: 760, margin: '0 auto' }}>
        <div className="flex justify-between items-center mb-3">
          <span className="badge badge-primary">{active.role}</span>
          <button className="btn btn-ghost btn-sm" onClick={() => setActive(null)}><RotateCcw size={14} /> All Scenarios</button>
        </div>
        {done ? (
          <div className="card" style={{ textAlign: 'center', padding: 40 }}>
            <div className="stat-label">Simulation Complete</div>
            <div className="stat-value mono mt-2" style={{ fontSize: '2.8rem', color: score >= 75 ? '#059669' : '#2563eb' }}>{score} / 100</div>
            <p className="mt-2">{score >= 75 ? 'Excellent engineering judgment under pressure!' : 'Good practice—replay to master best-practice trade-offs.'}</p>
            <button className="btn btn-primary mt-4" onClick={() => setActive(null)}>Try Another Role</button>
          </div>
        ) : (
          <div className="card flex-col gap-3">
            <div className="stat-label">Decision {step + 1} of {active.scenarios.length}</div>
            <h2>{sc.context}</h2>
            <p style={{ fontWeight: 600, color: '#0f172a' }}>{sc.prompt}</p>
            <div className="flex-col gap-2">
              {sc.options.map((o, idx) => (
                <button
                  key={idx}
                  disabled={Boolean(feedback)}
                  className="card card-tight"
                  style={{ textAlign: 'left', cursor: feedback ? 'default' : 'pointer' }}
                  onClick={() => choose(o)}
                >
                  {o.text}
                </button>
              ))}
            </div>
            {feedback && (
              <div style={{ padding: 14, borderRadius: 12, background: feedback.score >= 30 ? '#ecfdf5' : '#fffbeb', border: '1px solid #e3e8f2' }}>
                <strong>+{feedback.score} pts — </strong>{feedback.feedback}
                <div className="mt-3"><button className="btn btn-primary btn-sm" onClick={next}>Continue</button></div>
              </div>
            )}
          </div>
        )}
      </div>
    );
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>Day-in-the-Life Task Simulations</h1>
          <p style={{ marginTop: 4 }}>Handle realistic on-the-job production incidents, analytics discrepancies, and ML bugs.</p>
        </div>
      </div>
      <div className="grid grid-3">
        {sims.map((s) => (
          <div key={s.id} className="card card-hover flex-col gap-3">
            <span className="badge badge-primary" style={{ alignSelf: 'flex-start' }}>{s.role}</span>
            <h3>{s.title}</h3>
            <p style={{ fontSize: '0.86rem' }}>{s.summary}</p>
            <div style={{ fontSize: '0.76rem', color: '#64748b' }}>~{s.duration_min} min · {s.scenarios.length} decisions</div>
            <button className="btn btn-dark btn-sm" style={{ marginTop: 'auto' }} onClick={() => { setActive(s); setStep(0); setScore(0); setFeedback(null); setDone(false); }}>
              <Play size={14} /> Start Simulation
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
