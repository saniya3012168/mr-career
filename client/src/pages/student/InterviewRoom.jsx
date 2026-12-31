import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  ResponsiveContainer, RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar,
} from 'recharts';
import { Mic, MicOff, Timer, ArrowRight, RotateCcw, Users, Sparkles } from 'lucide-react';
import { api } from '../../lib/api';
import { useAuth } from '../../context/AuthContext';
import AvatarStage, { useSpeech, useListen } from '../../components/avatar/AvatarStage';

export default function InterviewRoom() {
  const { toast, refreshMe } = useAuth();
  const [stage, setStage] = useState('setup'); // setup | room | report
  const [roles, setRoles] = useState([]);
  const [occId, setOccId] = useState('');
  const [type, setType] = useState('mixed');
  const [pressure, setPressure] = useState('friendly_hr');
  const [isPanel, setIsPanel] = useState(false);
  const [length, setLength] = useState(5);

  const [sessionId, setSessionId] = useState(null);
  const [currentQ, setCurrentQ] = useState(null);
  const [currentIdx, setCurrentIdx] = useState(0);
  const [totalQ, setTotalQ] = useState(5);
  const [timer, setTimer] = useState(90);
  const [answer, setAnswer] = useState('');
  const [lastEval, setLastEval] = useState(null);
  const [isFollowup, setIsFollowup] = useState(false);
  const [busy, setBusy] = useState(false);
  const [report, setReport] = useState(null);
  const [newScore, setNewScore] = useState(null);

  const speech = useSpeech();
  const listen = useListen((txt) => setAnswer(txt));

  useEffect(() => {
    api('/api/careers/recommend').then((r) => {
      setRoles(r.all_careers || []);
      setOccId(r.target_occupation_id || r.all_careers?.[0]?.id || 1);
    });
  }, []);

  useEffect(() => {
    if (stage !== 'room' || timer <= 0) return;
    const iv = setInterval(() => setTimer((t) => t - 1), 1000);
    return () => clearInterval(iv);
  }, [stage, timer]);

  const startSession = async () => {
    setBusy(true);
    try {
      const res = await api('/api/interview/start', {
        method: 'POST',
        body: { occupation_id: Number(occId), type, pressure, is_panel: isPanel, length: Number(length) },
      });
      setSessionId(res.session_id);
      setCurrentQ(res.question);
      setCurrentIdx(0);
      setTotalQ(res.total_questions);
      setTimer(res.timer_sec);
      setAnswer('');
      setLastEval(null);
      setIsFollowup(false);
      setStage('room');
      speech.speak(res.question.question, pressure);
    } catch (err) {
      toast(err.message, 'error');
    } finally {
      setBusy(false);
    }
  };

  const submitAnswer = async () => {
    if (!answer.trim()) {
      toast('Please type or speak your answer first.', 'error');
      return;
    }
    listen.stop();
    speech.stop();
    setBusy(true);
    try {
      const res = await api('/api/interview/answer', {
        method: 'POST',
        body: {
          session_id: sessionId,
          answer_text: answer,
          current_index: currentIdx,
          is_followup: isFollowup,
          question_text: currentQ.question,
        },
      });
      setLastEval(res.evaluation);
      setAnswer('');
      if (res.done) {
        const fin = await api('/api/interview/finish', { method: 'POST', body: { session_id: sessionId } });
        setReport(fin.report);
        setNewScore(fin.score);
        setStage('report');
        refreshMe();
        toast(`Interview finished! Skill Score updated: ${fin.score.total}/900`, 'success');
      } else {
        setCurrentQ(res.next_question);
        setCurrentIdx(res.current_index);
        setIsFollowup(Boolean(res.is_followup));
        setTimer(pressure === 'stress' ? 60 : 90);
        speech.speak(res.next_question.question, pressure);
      }
    } catch (err) {
      toast(err.message, 'error');
    } finally {
      setBusy(false);
    }
  };

  if (stage === 'report' && report) {
    const radarData = [
      { metric: 'Relevance', score: report.radar.relevance },
      { metric: 'Depth', score: report.radar.depth },
      { metric: 'Clarity', score: report.radar.clarity },
      { metric: 'Structure', score: report.radar.structure },
    ];
    return (
      <div>
        <div className="page-header">
          <div>
            <h1>Interview Performance Report</h1>
            <p style={{ marginTop: 4 }}>Closed-loop Interview-to-Score update completed.</p>
          </div>
          <div className="flex gap-2">
            <button className="btn btn-secondary" onClick={() => setStage('setup')}><RotateCcw size={15} /> New Session</button>
            <Link to="/dashboard" className="btn btn-primary">View Updated Score <ArrowRight size={15} /></Link>
          </div>
        </div>
        <div className="grid grid-3 mb-4">
          <div className="card"><div className="stat-label">Interview Score</div><div className="stat-value mono" style={{ color: '#059669' }}>{report.out_of_10} / 10</div><p style={{ fontSize: '0.8rem', marginTop: 4 }}>{report.total_score}% overall rubric rating</p></div>
          <div className="card"><div className="stat-label">New Skill Score</div><div className="stat-value mono" style={{ color: '#2563eb' }}>{newScore?.total ?? '—'} / 900</div><p style={{ fontSize: '0.8rem', marginTop: 4 }}>150-pt interview bucket unlocked!</p></div>
          <div className="card"><div className="stat-label">Filler Words</div><div className="stat-value mono">{report.total_fillers}</div><p style={{ fontSize: '0.8rem', marginTop: 4 }}>um, uh, like, basically, you know</p></div>
        </div>

        <div className="grid grid-main-side mb-4">
          <div className="card">
            <h3 className="mb-3">Rubric Radar Chart</h3>
            <div style={{ width: '100%', height: 270 }}>
              <ResponsiveContainer>
                <RadarChart data={radarData}>
                  <PolarGrid />
                  <PolarAngleAxis dataKey="metric" />
                  <PolarRadiusAxis domain={[0, 10]} />
                  <Radar name="Score" dataKey="score" stroke="#2563eb" fill="#2563eb" fillOpacity={0.25} />
                </RadarChart>
              </ResponsiveContainer>
            </div>
          </div>
          <div className="flex-col gap-3">
            <div className="card" style={{ background: '#ecfdf5', borderColor: '#a7f3d0' }}>
              <div className="stat-label" style={{ color: '#059669' }}>Best Answer ({report.best_answer.score}/10)</div>
              <p style={{ fontWeight: 600, color: '#0f172a', marginTop: 6, fontSize: '0.88rem' }}>{report.best_answer.question}</p>
            </div>
            <div className="card" style={{ background: '#fef2f2', borderColor: '#fecaca' }}>
              <div className="stat-label" style={{ color: '#dc2626' }}>Weakest Answer ({report.weakest_answer.score}/10)</div>
              <p style={{ fontWeight: 600, color: '#0f172a', marginTop: 6, fontSize: '0.88rem' }}>{report.weakest_answer.question}</p>
              <p style={{ fontSize: '0.8rem', marginTop: 6 }}>Tip: {report.weakest_answer.tip}</p>
            </div>
            <div className="card">
              <h3 className="mb-2">Next Practice Steps</h3>
              <div className="flex-col gap-2">
                {report.practice_tasks.map((t) => (
                  <Link key={t.title} to={t.link} className="btn btn-secondary btn-sm" style={{ justifyContent: 'space-between' }}>
                    {t.title} <ArrowRight size={13} />
                  </Link>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (stage === 'room' && currentQ) {
    return (
      <div>
        <div className="page-header">
          <div>
            <h1>{isPanel ? 'Panel Interview (3 Roles)' : 'Adaptive Interview Room'}</h1>
            <p style={{ marginTop: 4 }}>Question {Math.min(currentIdx + 1, totalQ)} of {totalQ} · Skill focus: <strong>{currentQ.skill_name}</strong></p>
          </div>
          <div className="flex items-center gap-2">
            <span className={`badge mono ${timer < 15 ? 'badge-crimson' : 'badge-amber'}`} style={{ padding: '7px 12px', fontSize: '0.86rem' }}>
              <Timer size={14} /> {timer}s
            </span>
          </div>
        </div>

        <div className="grid grid-main-side">
          <div className="card flex-col gap-4">
            <div className="flex items-center gap-2 flex-wrap">
              <span className="badge badge-primary">{currentQ.interviewer_role}</span>
              <span className="badge badge-neutral" style={{ textTransform: 'capitalize' }}>{currentQ.difficulty}</span>
              {isFollowup && <span className="badge badge-amber"><Sparkles size={11} /> Adaptive Follow-up</span>}
            </div>
            <h2 style={{ fontSize: '1.3rem', lineHeight: 1.4 }}>{currentQ.question}</h2>

            {lastEval && (
              <div style={{ background: '#f8fafc', border: '1px solid #e3e8f2', borderRadius: 12, padding: 12, fontSize: '0.83rem' }}>
                <div className="flex items-center justify-between">
                  <strong>Previous Answer Score: <span className="mono" style={{ color: '#2563eb' }}>{lastEval.avg_score}/10</span></strong>
                  <span className="badge badge-neutral">Fillers: {lastEval.filler_count}</span>
                </div>
                <p style={{ marginTop: 4 }}>Tip: {lastEval.tip}</p>
              </div>
            )}

            <div className="field">
              <label>Your Answer (voice or typed, max 1200 chars)</label>
              <textarea
                className="textarea"
                style={{ minHeight: 150 }}
                value={answer}
                maxLength={1200}
                onChange={(e) => setAnswer(e.target.value)}
                placeholder="Use STAR (Situation, Task, Action, Result) and mention concrete tools or metrics…"
              />
            </div>

            {listen.error && <div style={{ fontSize: '0.78rem', color: '#d97706' }}>{listen.error}</div>}
            <div className="flex justify-between items-center flex-wrap gap-2">
              <button
                type="button"
                className={`btn ${listen.isListening ? 'btn-danger' : 'btn-secondary'}`}
                onClick={listen.isListening ? listen.stop : listen.start}
              >
                {listen.isListening ? <><MicOff size={16} /> Stop Recording</> : <><Mic size={16} /> Speak Answer</>}
              </button>
              <button className="btn btn-primary btn-lg" onClick={submitAnswer} disabled={busy}>
                {busy ? 'Evaluating…' : 'Submit Answer'} <ArrowRight size={16} />
              </button>
            </div>
          </div>

          <AvatarStage
            roleLabel={currentQ.interviewer_role}
            mode={pressure}
            isSpeaking={speech.isSpeaking}
            muted={speech.muted}
            onToggleMute={speech.toggleMute}
          />
        </div>
      </div>
    );
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>Adaptive &amp; Panel Interview Room</h1>
          <p style={{ marginTop: 4 }}>60% of questions target your skill gaps and 40% test your strengths—directly updating your 900-pt score.</p>
        </div>
      </div>

      <div className="grid grid-main-side">
        <div className="card flex-col gap-4">
          <div className="grid grid-2">
            <div className="field">
              <label>Target Role</label>
              <select className="select" value={occId} onChange={(e) => setOccId(e.target.value)}>
                {roles.map((r) => <option key={r.id} value={r.id}>{r.title}</option>)}
              </select>
            </div>
            <div className="field">
              <label>Interview Type</label>
              <select className="select" value={type} onChange={(e) => setType(e.target.value)}>
                <option value="mixed">Mixed (Tech + HR)</option>
                <option value="tech">Technical Deep Dive</option>
                <option value="hr">Behavioral / HR</option>
              </select>
            </div>
          </div>

          <div className="field">
            <label>Pressure Mode (F5)</label>
            <div className="grid grid-3">
              {[
                { key: 'friendly_hr', title: 'Friendly HR', sub: 'Warm, 90s timer' },
                { key: 'strict_tech', title: 'Strict Tech Lead', sub: 'Probing trade-offs' },
                { key: 'stress', title: 'Stress Mode', sub: 'Direct, 60s timer' },
              ].map((m) => (
                <button
                  key={m.key}
                  type="button"
                  className={`card card-tight ${pressure === m.key ? '' : ''}`}
                  style={{
                    textAlign: 'left', cursor: 'pointer',
                    borderColor: pressure === m.key ? '#2563eb' : '#e3e8f2',
                    background: pressure === m.key ? '#eff6ff' : '#fff',
                  }}
                  onClick={() => setPressure(m.key)}
                >
                  <div style={{ fontWeight: 700, fontSize: '0.88rem' }}>{m.title}</div>
                  <div style={{ fontSize: '0.75rem', color: '#64748b' }}>{m.sub}</div>
                </button>
              ))}
            </div>
          </div>

          <div className="grid grid-2">
            <div className="field">
              <label>Number of Questions</label>
              <select className="select" value={length} onChange={(e) => setLength(e.target.value)}>
                <option value={3}>3 Questions (Quick ~4 min)</option>
                <option value={5}>5 Questions (Standard)</option>
                <option value={8}>8 Questions (Full Mock)</option>
              </select>
            </div>
            <div className="field">
              <label>Format (F14)</label>
              <label className="card card-tight flex items-center gap-2" style={{ cursor: 'pointer', marginTop: 1 }}>
                <input type="checkbox" checked={isPanel} onChange={(e) => setIsPanel(e.target.checked)} />
                <Users size={15} color="#2563eb" /> Enable 3-Interviewer Panel Mode
              </label>
            </div>
          </div>

          <button className="btn btn-primary btn-lg" onClick={startSession} disabled={busy}>
            <Mic size={17} /> {busy ? 'Preparing Interview Plan…' : 'Enter Interview Room'}
          </button>
        </div>

        <AvatarStage
          roleLabel={isPanel ? 'Panel: HR · Tech · Manager' : pressure === 'stress' ? 'Stress Interviewer' : pressure === 'strict_tech' ? 'Strict Tech Lead' : 'Friendly HR Coach'}
          mode={pressure}
          muted={speech.muted}
          onToggleMute={speech.toggleMute}
        />
      </div>
    </div>
  );
}
