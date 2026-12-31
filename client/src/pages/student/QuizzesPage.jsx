import React, { useEffect, useState } from 'react';
import { CheckCircle2, Clock, AlertTriangle, ArrowLeft, Award } from 'lucide-react';
import { api } from '../../lib/api';
import { useAuth } from '../../context/AuthContext';
import { Loader } from '../../components/common/UI';

export default function QuizzesPage() {
  const { toast, refreshMe } = useAuth();
  const [skills, setSkills] = useState([]);
  const [loading, setLoading] = useState(true);
  const [quiz, setQuiz] = useState(null);
  const [qIdx, setQIdx] = useState(0);
  const [answers, setAnswers] = useState({});
  const [timeLeft, setTimeLeft] = useState(600);
  const [tabWarnings, setTabWarnings] = useState(0);
  const [result, setResult] = useState(null);
  const [busy, setBusy] = useState(false);

  const loadSkills = () => api('/api/quiz/skills').then((d) => setSkills(d.skills || [])).finally(() => setLoading(false));
  useEffect(() => { loadSkills(); }, []);

  useEffect(() => {
    if (!quiz || result) return;
    const iv = setInterval(() => setTimeLeft((t) => Math.max(0, t - 1)), 1000);
    const onVis = () => { if (document.hidden) setTabWarnings((w) => w + 1); };
    document.addEventListener('visibilitychange', onVis);
    return () => { clearInterval(iv); document.removeEventListener('visibilitychange', onVis); };
  }, [quiz, result]);

  const start = async (skillId) => {
    setBusy(true);
    try {
      const d = await api('/api/quiz/start', { method: 'POST', body: { skill_id: skillId } });
      setQuiz(d);
      setQIdx(0);
      setAnswers({});
      setTimeLeft(d.time_limit_sec || 600);
      setTabWarnings(0);
      setResult(null);
    } catch (err) {
      toast(err.message, 'error');
    } finally {
      setBusy(false);
    }
  };

  const submit = async () => {
    setBusy(true);
    try {
      const d = await api('/api/quiz/submit', {
        method: 'POST',
        body: { skill_id: quiz.skill.id, answers, duration_sec: 600 - timeLeft },
      });
      setResult(d);
      refreshMe();
      toast(d.passed ? `Passed with ${d.score_pct}%! Skill Verified Level 1 awarded.` : `Scored ${d.score_pct}%. Review explanations below.`, d.passed ? 'success' : 'info');
      loadSkills();
    } catch (err) {
      toast(err.message, 'error');
    } finally {
      setBusy(false);
    }
  };

  if (loading) return <Loader />;

  if (result && quiz) {
    return (
      <div>
        <div className="page-header">
          <div>
            <h1>{quiz.skill.name} Quiz Result</h1>
            <p style={{ marginTop: 4 }}>{result.passed ? 'Congratulations — Verified Level 1 unlocked!' : 'Pass mark is 70%. Study the explanations and retry.'}</p>
          </div>
          <button className="btn btn-secondary" onClick={() => { setQuiz(null); setResult(null); }}><ArrowLeft size={15} /> Back to Quizzes</button>
        </div>

        <div className="grid grid-3 mb-4">
          <div className="card"><div className="stat-label">Score</div><div className="stat-value mono" style={{ color: result.passed ? '#059669' : '#dc2626' }}>{result.score_pct}%</div><p style={{ fontSize: '0.82rem' }}>{result.correct} / {result.total} correct</p></div>
          <div className="card"><div className="stat-label">Skill Score</div><div className="stat-value mono" style={{ color: '#2563eb' }}>{result.score?.total ?? '—'} / 900</div></div>
          <div className="card"><div className="stat-label">Tab Warnings</div><div className="stat-value mono">{tabWarnings}</div></div>
        </div>

        <div className="flex-col gap-3">
          {result.review.map((r, i) => (
            <div key={r.id} className="card" style={{ borderLeft: `4px solid ${r.is_correct ? '#059669' : '#dc2626'}` }}>
              <div style={{ fontWeight: 700, fontSize: '0.94rem' }}>Q{i + 1}. {r.question}</div>
              <div className="flex flex-wrap gap-3 mt-2" style={{ fontSize: '0.84rem' }}>
                <span>Your answer: <strong style={{ color: r.is_correct ? '#059669' : '#dc2626' }}>{r.chosen_text}</strong></span>
                {!r.is_correct && <span>Correct: <strong style={{ color: '#059669' }}>{r.correct_text}</strong></span>}
              </div>
              <p style={{ fontSize: '0.82rem', marginTop: 6 }}>{r.explanation}</p>
            </div>
          ))}
        </div>
      </div>
    );
  }

  if (quiz) {
    const q = quiz.questions[qIdx];
    const mins = Math.floor(timeLeft / 60);
    const secs = String(timeLeft % 60).padStart(2, '0');
    return (
      <div style={{ maxWidth: 780, margin: '0 auto' }}>
        <div className="flex justify-between items-center mb-3 flex-wrap gap-2">
          <div className="flex items-center gap-2">
            <span className="badge badge-primary">{quiz.skill.name}</span>
            <span className="badge badge-neutral">Question {qIdx + 1} / {quiz.questions.length}</span>
            {tabWarnings > 0 && <span className="badge badge-crimson"><AlertTriangle size={12} /> {tabWarnings} tab switch</span>}
          </div>
          <span className="badge badge-amber mono" style={{ padding: '6px 12px' }}><Timer size={13} /> {mins}:{secs}</span>
        </div>
        <div className="progress-track mb-4">
          <div className="progress-fill" style={{ width: `${((qIdx + 1) / quiz.questions.length) * 100}%`, background: '#2563eb' }} />
        </div>

        <div className="card" style={{ padding: 28 }}>
          <h2 style={{ fontSize: '1.22rem', marginBottom: 20 }}>{q.question}</h2>
          <div className="flex-col gap-2">
            {q.options.map((opt) => {
              const selected = answers[q.id] === opt.orig_index;
              return (
                <button
                  key={opt.orig_index}
                  type="button"
                  onClick={() => setAnswers({ ...answers, [q.id]: opt.orig_index })}
                  className="card card-tight"
                  style={{
                    textAlign: 'left', cursor: 'pointer', fontWeight: 500,
                    borderColor: selected ? '#2563eb' : '#e3e8f2',
                    background: selected ? '#eff6ff' : '#fff',
                  }}
                >
                  {opt.text}
                </button>
              );
            })}
          </div>
          <div className="flex justify-between items-center mt-5">
            <button className="btn btn-secondary" disabled={qIdx === 0} onClick={() => setQIdx(qIdx - 1)}>Previous</button>
            {qIdx < quiz.questions.length - 1 ? (
              <button className="btn btn-primary" onClick={() => setQIdx(qIdx + 1)}>Next Question</button>
            ) : (
              <button className="btn btn-emerald" onClick={submit} disabled={busy}>{busy ? 'Grading…' : 'Submit Quiz'}</button>
            )}
          </div>
        </div>
      </div>
    );
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>Skill Verification Quizzes</h1>
          <p style={{ marginTop: 4 }}>Score 70%+ to earn Verified Level 1 and boost your 900-point Skill Score.</p>
        </div>
      </div>
      <div className="grid grid-3">
        {skills.map((s) => (
          <div key={s.id} className="card card-hover flex-col gap-3">
            <div className="flex justify-between items-start">
              <div>
                <span className="badge badge-neutral">{s.category}</span>
                <h3 style={{ marginTop: 6 }}>{s.name}</h3>
              </div>
              {s.passed && <span className="badge badge-emerald"><CheckCircle2 size={12} /> Verified</span>}
            </div>
            <div style={{ fontSize: '0.82rem', color: '#475569' }}>
              {s.question_count} MCQs · 10 min · Pass: 70%
              {s.best_score != null && <div>Best score: <strong className="mono">{s.best_score}%</strong></div>}
            </div>
            <button className="btn btn-primary btn-sm" style={{ marginTop: 'auto' }} onClick={() => start(s.id)} disabled={busy}>
              <Award size={14} /> {s.passed ? 'Practice Again' : 'Start Verification Quiz'}
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
