import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowRight, ShieldCheck, Mic, Code2, ClipboardCheck,
  Users, Star, Video, Phone, MessageSquare, CheckCircle2,
} from 'lucide-react';
import { api } from '../lib/api';
import { formatINR } from '../lib/format';

export default function Landing() {
  const [consultants, setConsultants] = useState([]);

  useEffect(() => {
    api('/api/consultants')
      .then((d) => setConsultants((d.consultants || []).slice(0, 3)))
      .catch(() => {});
  }, []);

  return (
    <div style={{ background: '#ffffff', minHeight: '100vh' }}>
      {/* Public Top Nav */}
      <header style={{ borderBottom: '1px solid #e3e8f2', background: 'rgba(255,255,255,0.92)', backdropFilter: 'blur(8px)', position: 'sticky', top: 0, zIndex: 20 }}>
        <div style={{ maxWidth: 1200, margin: '0 auto', padding: '14px 24px', display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 16 }}>
          <Link to="/" className="flex items-center gap-2" style={{ fontFamily: 'var(--font-display)', fontWeight: 800, fontSize: '1.15rem' }}>
            <div className="brand-mark">M</div>
            <span>Mr.Career <span style={{ color: '#2563eb' }}>2.0</span></span>
          </Link>
          <div className="flex items-center gap-2 flex-wrap">
            <Link to="/consultants" className="btn btn-ghost btn-sm">Consultants</Link>
            <Link to="/login?role=consultant" className="btn btn-ghost btn-sm">Consultant Login</Link>
            <Link to="/login?role=admin" className="btn btn-secondary btn-sm">Admin Portal</Link>
            <Link to="/login?role=student" className="btn btn-primary btn-sm">Student Login <ArrowRight size={14} /></Link>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section style={{ background: 'linear-gradient(180deg, #f6f8fd 0%, #ffffff 100%)', borderBottom: '1px solid #e3e8f2' }}>
        <div style={{ maxWidth: 1200, margin: '0 auto', padding: '68px 24px 72px', display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: 48, alignItems: 'center' }}>
          <div>
            <div style={{ fontSize: '0.8rem', fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.09em', color: '#2563eb', marginBottom: 14 }}>
              AI Career Intelligence &amp; Consulting Agency
            </div>
            <h1 style={{ fontSize: 'clamp(2.2rem, 4vw, 3.2rem)', fontWeight: 800, lineHeight: 1.1, letterSpacing: '-0.035em', color: '#0f172a' }}>
              Verify your skills. Ace the interview. Talk to real mentors live.
            </h1>
            <p style={{ fontSize: '1.06rem', color: '#475569', marginTop: 18, maxWidth: 540, lineHeight: 1.65 }}>
              Mr.Career 2.0 joins resume analysis, verified coding &amp; quizzes, live avatar mock interviews, and instant 1:1 career consultant bookings inside one closed-loop 900-point readiness score.
            </p>
            <div className="flex items-center gap-3 flex-wrap" style={{ marginTop: 28 }}>
              <Link to="/login?role=student&mode=register" className="btn btn-primary btn-lg">
                Start Free as Student <ArrowRight size={17} />
              </Link>
              <Link to="/consultants" className="btn btn-secondary btn-lg">
                Browse Live Consultants
              </Link>
            </div>
            <div className="flex items-center gap-4 flex-wrap" style={{ marginTop: 24, fontSize: '0.84rem', color: '#64748b' }}>
              <span className="flex items-center gap-1"><CheckCircle2 size={15} color="#059669" /> 900-pt Verified Score</span>
              <span className="flex items-center gap-1"><CheckCircle2 size={15} color="#059669" /> Instant Chat / Call / Video</span>
              <span className="flex items-center gap-1"><CheckCircle2 size={15} color="#059669" /> Strict Privacy RLS</span>
            </div>
          </div>

          {/* Right: Closed-loop Executive Showcase Card */}
          <div className="card" style={{ padding: 28, boxShadow: 'var(--shadow-md)', borderRadius: 24 }}>
            <div className="flex justify-between items-center mb-4">
              <div>
                <div className="stat-label">Closed-Loop Score Engine</div>
                <h3 style={{ marginTop: 2 }}>Verified Readiness / 900</h3>
              </div>
              <span className="mono badge badge-emerald" style={{ fontSize: '0.95rem', padding: '6px 12px' }}>684 / 900</span>
            </div>
            <div className="flex-col gap-3">
              {[
                { label: 'Skill Match (Resume)', val: '248 / 300', pct: 83, color: '#2563eb' },
                { label: 'Verified Skills (Quiz + Code)', val: '188 / 250', pct: 75, color: '#059669' },
                { label: 'Adaptive Interview Room', val: '112 / 150', pct: 74, color: '#0d9488' },
                { label: 'Experience, Edu & Certs', val: '136 / 200', pct: 68, color: '#475569' },
              ].map((b) => (
                <div key={b.label}>
                  <div className="flex justify-between" style={{ fontSize: '0.82rem', marginBottom: 4 }}>
                    <span style={{ fontWeight: 600 }}>{b.label}</span>
                    <span className="mono" style={{ color: '#475569' }}>{b.val}</span>
                  </div>
                  <div className="progress-track">
                    <div className="progress-fill" style={{ width: `${b.pct}%`, background: b.color }} />
                  </div>
                </div>
              ))}
            </div>
            <div style={{ marginTop: 20, paddingTop: 16, borderTop: '1px solid #e3e8f2', display: 'flex', alignItems: 'center', justifyContent: 'space-between', fontSize: '0.82rem', color: '#475569' }}>
              <span>Every quiz, problem &amp; mock interview updates this score.</span>
              <span className="badge badge-primary">Live Loop</span>
            </div>
          </div>
        </div>
      </section>

      {/* Core Platform Pillars */}
      <section style={{ maxWidth: 1200, margin: '0 auto', padding: '64px 24px' }}>
        <div style={{ marginBottom: 32 }}>
          <div className="stat-label" style={{ color: '#2563eb' }}>Everything Connected</div>
          <h2 style={{ fontSize: '1.85rem', marginTop: 6 }}>One platform for AI prep and real consulting</h2>
        </div>
        <div className="grid grid-3">
          {[
            { icon: ClipboardCheck, title: 'Verified Skill Quizzes', desc: '10-minute timed MCQ exams with shuffling, anti-cheat warnings, explanations, and Verified Level badges.' },
            { icon: Code2, title: 'Browser Coding Arena', desc: 'Solve 15 DSA, SQL-style, and ML problems in Monaco Editor with safe sandboxed tests and instant feedback.' },
            { icon: Mic, title: 'Adaptive & Panel Interviews', desc: 'Voice-enabled avatar picks questions from your gaps in Friendly HR, Strict Tech Lead, or Stress modes.' },
            { icon: Users, title: 'Instant 1:1 Consultants', desc: 'Astrotalk-style live status, per-minute wallet chat/call or scheduled 15/30/60-min video mentoring slots.' },
            { icon: ShieldCheck, title: 'Agency Owner Console', desc: 'Manage employees/consultants, rates, bookings, placement batches, and revenue—with privacy-safe student analytics.' },
            { icon: Video, title: 'Advanced Career Lab', desc: 'Resume vs JD Heatmap, 6-month Future Simulator, Skill Decay & Market Pulse, Daily Streaks, and Role Simulations.' },
          ].map(({ icon: Icon, title, desc }) => (
            <div key={title} className="card card-hover">
              <div style={{ width: 42, height: 42, borderRadius: 11, background: '#eff6ff', color: '#2563eb', display: 'grid', placeItems: 'center', marginBottom: 14 }}>
                <Icon size={20} />
              </div>
              <h3>{title}</h3>
              <p style={{ fontSize: '0.88rem', marginTop: 6 }}>{desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Featured Live Consultants Preview */}
      {consultants.length > 0 && (
        <section style={{ background: '#f6f7fb', borderTop: '1px solid #e3e8f2', borderBottom: '1px solid #e3e8f2' }}>
          <div style={{ maxWidth: 1200, margin: '0 auto', padding: '64px 24px' }}>
            <div className="flex justify-between items-center flex-wrap gap-3 mb-4">
              <div>
                <div className="stat-label" style={{ color: '#059669' }}>Online Career Mentors</div>
                <h2 style={{ fontSize: '1.85rem', marginTop: 4 }}>Talk to verified agency consultants now</h2>
              </div>
              <Link to="/consultants" className="btn btn-secondary">View All Consultants <ArrowRight size={15} /></Link>
            </div>
            <div className="grid grid-3 mt-4">
              {consultants.map((c) => (
                <Link to={`/consultants/${c.id}`} key={c.id} className="card card-hover" style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
                  <div className="flex items-center gap-3">
                    <img src={c.avatar_url} alt={c.name} className="consultant-avatar" />
                    <div style={{ minWidth: 0 }}>
                      <div className="flex items-center gap-2">
                        <h3 style={{ fontSize: '1rem' }}>{c.name}</h3>
                        {c.status === 'online' && <span className="status-dot status-online" title="Online" />}
                      </div>
                      <p style={{ fontSize: '0.78rem', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{c.title}</p>
                      <div className="flex items-center gap-2 mt-1" style={{ fontSize: '0.78rem', fontWeight: 600 }}>
                        <span style={{ color: '#d97706', display: 'inline-flex', alignItems: 'center', gap: 3 }}><Star size={13} fill="#d97706" /> {c.rating_avg}</span>
                        <span style={{ color: '#64748b' }}>• {c.experience_years} yrs exp</span>
                      </div>
                    </div>
                  </div>
                  <div className="flex flex-wrap gap-1">
                    {c.specializations.slice(0, 3).map((s) => <span key={s} className="badge badge-neutral">{s}</span>)}
                  </div>
                  <div className="flex justify-between items-center" style={{ marginTop: 'auto', paddingTop: 10, borderTop: '1px solid #eef2f7' }}>
                    <span className="mono" style={{ fontWeight: 700, color: '#059669' }}>{formatINR(c.rate_per_min)}/min</span>
                    <div className="flex items-center gap-2" style={{ color: '#475569' }}>
                      <MessageSquare size={15} /> <Phone size={15} /> <Video size={15} />
                    </div>
                  </div>
                </Link>
              ))}
            </div>
          </div>
        </section>
      )}

      {/* 3-Role Portals Footer Strip */}
      <section style={{ maxWidth: 1200, margin: '0 auto', padding: '56px 24px 68px' }}>
        <div className="card card-dark" style={{ padding: 36, display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 24 }}>
          <div>
            <h2>Dedicated Login Portals for Every Role</h2>
            <p style={{ marginTop: 6, maxWidth: 540 }}>
              Students track &amp; verify their career readiness, consultants manage schedules and mentor live, and the agency owner oversees operations with strict student privacy.
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            <Link to="/login?role=student" className="btn btn-primary">Student Login</Link>
            <Link to="/login?role=consultant" className="btn" style={{ background: '#1e293b', color: '#fff', borderColor: 'rgba(255,255,255,0.16)' }}>Consultant Login</Link>
            <Link to="/login?role=admin" className="btn" style={{ background: '#fff', color: '#0f172a' }}>Admin Login</Link>
          </div>
        </div>
      </section>
    </div>
  );
}
