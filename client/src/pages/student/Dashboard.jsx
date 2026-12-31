import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  ResponsiveContainer, AreaChart, Area, XAxis, YAxis, Tooltip, CartesianGrid,
} from 'recharts';
import {
  ArrowRight, FileUp, Mic, ClipboardCheck, Code2, Users, Star,
  Lock, CheckCircle2, TrendingUp, Briefcase,
} from 'lucide-react';
import { api } from '../../lib/api';
import { useAuth } from '../../context/AuthContext';
import { ScoreGauge, Loader } from '../../components/common/UI';
import { formatDate, formatINR } from '../../lib/format';

export default function Dashboard() {
  const { user, wallet } = useAuth();
  const [scoreData, setScoreData] = useState(null);
  const [careers, setCareers] = useState([]);
  const [jobs, setJobs] = useState([]);
  const [gap, setGap] = useState(null);
  const [consultants, setConsultants] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api('/api/score'),
      api('/api/careers/recommend'),
      api('/api/jobs/recommend'),
      api('/api/gap'),
      api('/api/consultants?status=online'),
    ])
      .then(([sc, cr, jb, gp, co]) => {
        setScoreData(sc);
        setCareers((cr.careers || []).slice(0, 3));
        setJobs((jb.jobs || []).slice(0, 4));
        setGap(gp);
        setConsultants((co.consultants || []).slice(0, 3));
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <Loader text="Calculating your verified readiness score…" />;

  const score = scoreData?.score || { total: 0, breakdown: {}, interview_locked: true };
  const history = (scoreData?.history || []).map((h, i) => ({
    label: formatDate(h.created_at) || `#${i + 1}`,
    score: Math.round(h.total),
  }));

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>Welcome back, {user?.name?.split(' ')[0]}</h1>
          <p style={{ marginTop: 4 }}>
            Target Role: <strong style={{ color: '#0f172a' }}>{score?.occupation?.title || 'Select a role'}</strong>
            {' · '}Readiness: <strong style={{ color: '#2563eb' }}>{gap?.readiness_pct ?? 0}%</strong>
          </p>
        </div>
        <div className="flex gap-2 flex-wrap">
          <Link to="/resume" className="btn btn-secondary"><FileUp size={15} /> Upload Resume</Link>
          <Link to="/consultants" className="btn btn-primary"><Users size={15} /> Talk to Consultant</Link>
        </div>
      </div>

      {/* Quick Action Strip */}
      <div className="grid grid-4 mb-4">
        <Link to="/quizzes" className="card card-tight card-hover flex items-center gap-3">
          <div style={{ width: 40, height: 40, borderRadius: 11, background: '#eff6ff', color: '#2563eb', display: 'grid', placeItems: 'center' }}><ClipboardCheck size={19} /></div>
          <div><div style={{ fontWeight: 700, fontSize: '0.9rem' }}>Skill Quizzes</div><div style={{ fontSize: '0.76rem', color: '#64748b' }}>Earn Level 1 badge</div></div>
        </Link>
        <Link to="/coding" className="card card-tight card-hover flex items-center gap-3">
          <div style={{ width: 40, height: 40, borderRadius: 11, background: '#f0fdfa', color: '#0d9488', display: 'grid', placeItems: 'center' }}><Code2 size={19} /></div>
          <div><div style={{ fontWeight: 700, fontSize: '0.9rem' }}>Coding Arena</div><div style={{ fontSize: '0.76rem', color: '#64748b' }}>Earn Level 2 badge</div></div>
        </Link>
        <Link to="/interview" className="card card-tight card-hover flex items-center gap-3">
          <div style={{ width: 40, height: 40, borderRadius: 11, background: '#fffbeb', color: '#d97706', display: 'grid', placeItems: 'center' }}><Mic size={19} /></div>
          <div>
            <div style={{ fontWeight: 700, fontSize: '0.9rem' }}>Mock Interview</div>
            <div style={{ fontSize: '0.76rem', color: '#64748b' }}>
              {score.interview_locked ? <span style={{ display: 'inline-flex', alignItems: 'center', gap: 3 }}><Lock size={11} /> Unlock 150 pts</span> : 'Boost Level 3'}
            </div>
          </div>
        </Link>
        <Link to="/wallet" className="card card-tight card-hover flex items-center gap-3">
          <div style={{ width: 40, height: 40, borderRadius: 11, background: '#ecfdf5', color: '#059669', display: 'grid', placeItems: 'center' }}><TrendingUp size={19} /></div>
          <div><div className="mono" style={{ fontWeight: 700, fontSize: '0.92rem' }}>{formatINR(wallet?.balance || 0)}</div><div style={{ fontSize: '0.76rem', color: '#64748b' }}>Consultant Wallet</div></div>
        </Link>
      </div>

      {/* Main Grid: Score Breakdown + History & Gaps */}
      <div className="grid grid-main-side mb-4">
        <div className="flex-col gap-4">
          {/* Score Trend Chart */}
          <div className="card">
            <div className="flex justify-between items-center mb-3">
              <div>
                <h3>Skill Score Progression</h3>
                <p style={{ fontSize: '0.82rem' }}>Updated automatically after every resume, quiz, coding, or interview event.</p>
              </div>
              <Link to="/simulator" className="btn btn-ghost btn-sm">Simulate Future <ArrowRight size={13} /></Link>
            </div>
            <div style={{ width: '100%', height: 220 }}>
              {history.length > 0 ? (
                <ResponsiveContainer>
                  <AreaChart data={history} margin={{ top: 10, right: 12, left: -16, bottom: 0 }}>
                    <defs>
                      <linearGradient id="scoreFill" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#2563eb" stopOpacity={0.22} />
                        <stop offset="95%" stopColor="#2563eb" stopOpacity={0} />
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" vertical={false} />
                    <XAxis dataKey="label" tick={{ fontSize: 11, fill: '#64748b' }} axisLine={false} tickLine={false} />
                    <YAxis domain={[0, 900]} tick={{ fontSize: 11, fill: '#64748b' }} axisLine={false} tickLine={false} />
                    <Tooltip contentStyle={{ borderRadius: 10, border: '1px solid #e2e8f0' }} />
                    <Area type="monotone" dataKey="score" stroke="#2563eb" strokeWidth={2.5} fill="url(#scoreFill)" />
                  </AreaChart>
                </ResponsiveContainer>
              ) : (
                <div style={{ height: '100%', display: 'grid', placeItems: 'center', color: '#64748b', fontSize: '0.88rem' }}>
                  Complete a quiz or upload your resume to start tracking your score trend.
                </div>
              )}
            </div>
          </div>

          {/* Priority Skill Gaps */}
          <div className="card">
            <div className="flex justify-between items-center mb-3">
              <h3>Skill Gap Snapshot — {gap?.occupation?.title}</h3>
              <Link to="/skill-gap" className="btn btn-ghost btn-sm">Full Analysis <ArrowRight size={13} /></Link>
            </div>
            <div className="grid grid-3">
              <div>
                <div className="stat-label" style={{ color: '#059669', marginBottom: 8 }}>Matched ({gap?.matched?.length || 0})</div>
                <div className="flex flex-wrap gap-1">
                  {(gap?.matched || []).slice(0, 6).map((s) => <span key={s.skill_id} className="badge badge-emerald"><CheckCircle2 size={11} /> {s.name}</span>)}
                </div>
              </div>
              <div>
                <div className="stat-label" style={{ color: '#d97706', marginBottom: 8 }}>Weak ({gap?.weak?.length || 0})</div>
                <div className="flex flex-wrap gap-1">
                  {(gap?.weak || []).slice(0, 6).map((s) => <span key={s.skill_id} className="badge badge-amber">{s.name}</span>)}
                </div>
              </div>
              <div>
                <div className="stat-label" style={{ color: '#dc2626', marginBottom: 8 }}>Missing ({gap?.missing?.length || 0})</div>
                <div className="flex flex-wrap gap-1">
                  {(gap?.missing || []).slice(0, 6).map((s) => <span key={s.skill_id} className="badge badge-crimson">{s.name}</span>)}
                </div>
              </div>
            </div>
          </div>

          {/* Recommended Roles & Jobs */}
          <div className="grid grid-2">
            <div className="card">
              <div className="flex justify-between items-center mb-3">
                <h3>Top Career Matches</h3>
                <Link to="/careers" className="btn btn-ghost btn-sm">All</Link>
              </div>
              <div className="flex-col gap-2">
                {careers.map((c) => (
                  <div key={c.id} className="flex justify-between items-center" style={{ padding: '9px 10px', borderRadius: 10, background: '#f8fafc', border: '1px solid #eef2f7' }}>
                    <div style={{ minWidth: 0 }}>
                      <div style={{ fontWeight: 600, fontSize: '0.88rem' }}>{c.title}</div>
                      <div style={{ fontSize: '0.75rem', color: '#64748b' }}>{c.avg_salary_lpa}</div>
                    </div>
                    <span className="mono badge badge-primary">{c.match_pct}%</span>
                  </div>
                ))}
              </div>
            </div>
            <div className="card">
              <div className="flex justify-between items-center mb-3">
                <h3>Matching Jobs</h3>
                <Link to="/jobs" className="btn btn-ghost btn-sm">Explore</Link>
              </div>
              <div className="flex-col gap-2">
                {jobs.map((j) => (
                  <div key={j.id} className="flex justify-between items-center" style={{ padding: '9px 10px', borderRadius: 10, background: '#f8fafc', border: '1px solid #eef2f7' }}>
                    <div style={{ minWidth: 0 }}>
                      <div style={{ fontWeight: 600, fontSize: '0.86rem', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{j.title}</div>
                      <div style={{ fontSize: '0.74rem', color: '#64748b', display: 'flex', alignItems: 'center', gap: 4 }}>
                        <Briefcase size={11} /> {j.company} · {j.location}
                      </div>
                    </div>
                    <span className="mono badge badge-emerald">{j.match_pct}%</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* Right Column: Score Gauge */}
        <div className="flex-col gap-4">
          <div className="card">
            <h3 className="mb-3" style={{ textAlign: 'center' }}>Verified Skill Score</h3>
            <ScoreGauge score={score.total} max={900} size={186} breakdown={score.breakdown} />
          </div>
        </div>
      </div>

      {/* Live Online Consultants Strip */}
      {consultants.length > 0 && (
        <div className="card">
          <div className="flex justify-between items-center mb-3 flex-wrap gap-2">
            <div>
              <h3>Consultants Online Right Now</h3>
              <p style={{ fontSize: '0.82rem' }}>Instant chat, voice, or video mentoring with your Skill Score brief auto-attached.</p>
            </div>
            <Link to="/consultants" className="btn btn-secondary btn-sm">View All Mentors <ArrowRight size={13} /></Link>
          </div>
          <div className="grid grid-3">
            {consultants.map((c) => (
              <Link to={`/consultants/${c.id}`} key={c.id} className="card card-tight card-hover flex items-center gap-3">
                <img src={c.avatar_url} alt={c.name} className="consultant-avatar" style={{ width: 54, height: 54 }} />
                <div style={{ minWidth: 0, flex: 1 }}>
                  <div className="flex items-center gap-1">
                    <strong style={{ fontSize: '0.88rem' }}>{c.name}</strong>
                    <span className="status-dot status-online" />
                  </div>
                  <div style={{ fontSize: '0.75rem', color: '#64748b', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{c.specializations.slice(0, 2).join(', ')}</div>
                  <div className="flex justify-between items-center mt-1" style={{ fontSize: '0.76rem' }}>
                    <span style={{ color: '#d97706', fontWeight: 600, display: 'inline-flex', alignItems: 'center', gap: 2 }}><Star size={12} fill="#d97706" /> {c.rating_avg}</span>
                    <span className="mono" style={{ color: '#059669', fontWeight: 700 }}>{formatINR(c.rate_per_min)}/min</span>
                  </div>
                </div>
              </Link>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
