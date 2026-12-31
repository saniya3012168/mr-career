import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Star, Video, Phone, MessageSquare, Search, ShieldCheck, ArrowRight, Wallet } from 'lucide-react';
import { api } from '../../lib/api';
import { useAuth } from '../../context/AuthContext';
import { Loader, StatusPill } from '../../components/common/UI';
import { formatINR } from '../../lib/format';

export default function ConsultantsDirectory() {
  const { user, wallet } = useAuth();
  const [data, setData] = useState(null);
  const [spec, setSpec] = useState('');
  const [lang, setLang] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [q, setQ] = useState('');
  const [loading, setLoading] = useState(true);

  const load = (params = '') => {
    setLoading(true);
    api(`/api/consultants${params}`)
      .then(setData)
      .finally(() => setLoading(false));
  };

  useEffect(() => { load(''); }, []);

  const apply = () => {
    const p = new URLSearchParams();
    if (spec) p.set('specialization', spec);
    if (lang) p.set('language', lang);
    if (statusFilter) p.set('status', statusFilter);
    if (q) p.set('q', q);
    load(p.toString() ? `?${p.toString()}` : '');
  };

  const inner = (
    <div style={{ maxWidth: user ? '100%' : 1200, margin: user ? 0 : '0 auto', padding: user ? 0 : '32px 24px' }}>
      <div className="page-header">
        <div>
          <h1>Live Career Consultants</h1>
          <p style={{ marginTop: 4 }}>Connect instantly per minute or book a 15 / 30 / 60-min video mentoring slot—your Skill Score brief attaches automatically.</p>
        </div>
        {user?.role === 'student' && (
          <Link to="/wallet" className="btn btn-secondary">
            <Wallet size={15} /> Wallet: <span className="mono">{formatINR(wallet?.balance || 0)}</span>
          </Link>
        )}
      </div>

      {/* Filters */}
      <div className="card card-tight mb-4 flex flex-wrap gap-2 items-center">
        <div style={{ flex: '1 1 200px' }}>
          <input className="input" placeholder="Search mentor name, role, or skill…" value={q} onChange={(e) => setQ(e.target.value)} onKeyDown={(e) => e.key === 'Enter' && apply()} />
        </div>
        <select className="select" style={{ width: 'auto' }} value={spec} onChange={(e) => setSpec(e.target.value)}>
          <option value="">All Expertise</option>
          {(data?.specializations || []).map((s) => <option key={s} value={s}>{s}</option>)}
        </select>
        <select className="select" style={{ width: 'auto' }} value={lang} onChange={(e) => setLang(e.target.value)}>
          <option value="">All Languages</option>
          {(data?.languages || []).map((l) => <option key={l} value={l}>{l}</option>)}
        </select>
        <select className="select" style={{ width: 'auto' }} value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
          <option value="">Any Status</option>
          <option value="online">Online Now</option>
          <option value="busy">Busy</option>
          <option value="offline">Offline (Schedule)</option>
        </select>
        <button className="btn btn-primary" onClick={apply}><Search size={15} /> Filter</button>
      </div>

      {loading ? <Loader text="Loading verified consultants…" /> : (
        <div className="grid grid-3">
          {(data?.consultants || []).map((c) => (
            <div key={c.id} className="card card-hover flex-col gap-3">
              <div className="flex items-start gap-3">
                <img src={c.avatar_url} alt={c.name} className="consultant-avatar" />
                <div style={{ minWidth: 0, flex: 1 }}>
                  <div className="flex items-center justify-between gap-2">
                    <h3 style={{ fontSize: '1rem', display: 'flex', alignItems: 'center', gap: 5 }}>
                      {c.name} {c.is_verified && <ShieldCheck size={14} color="#2563eb" title="Verified Agency Mentor" />}
                    </h3>
                  </div>
                  <p style={{ fontSize: '0.78rem', marginTop: 2 }}>{c.title}</p>
                  <div className="flex items-center gap-2 mt-2 flex-wrap">
                    <StatusPill status={c.status} />
                    <span style={{ fontSize: '0.78rem', fontWeight: 700, color: '#d97706', display: 'inline-flex', alignItems: 'center', gap: 3 }}>
                      <Star size={12} fill="#d97706" /> {c.rating_avg} ({c.reviews_count})
                    </span>
                  </div>
                </div>
              </div>

              <div className="flex flex-wrap gap-1">
                {c.specializations.map((s) => <span key={s} className="badge badge-neutral">{s}</span>)}
              </div>

              <div style={{ fontSize: '0.78rem', color: '#64748b' }}>
                {c.experience_years} yrs exp · {c.total_sessions} sessions · {c.languages.join(', ')}
              </div>

              <div style={{ marginTop: 'auto', paddingTop: 12, borderTop: '1px solid #eef2f7', display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 8 }}>
                <div>
                  <div className="mono" style={{ fontWeight: 800, color: '#059669', fontSize: '0.96rem' }}>
                    {formatINR(c.rate_per_min)}<span style={{ fontSize: '0.72rem', fontWeight: 500, color: '#64748b' }}>/min</span>
                  </div>
                  <div style={{ fontSize: '0.7rem', color: '#64748b' }}>or {formatINR(c.slot_price_30m)} / 30m slot</div>
                </div>
                <div className="flex items-center gap-1" style={{ color: '#475569' }}>
                  {c.modes.includes('chat') && <MessageSquare size={14} />}
                  {c.modes.includes('audio') && <Phone size={14} />}
                  {c.modes.includes('video') && <Video size={14} />}
                </div>
                <Link to={`/consultants/${c.id}`} className={`btn btn-sm ${c.status === 'online' ? 'btn-emerald' : 'btn-primary'}`}>
                  {c.status === 'online' ? 'Connect' : 'Schedule'} <ArrowRight size={13} />
                </Link>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );

  if (!user) {
    return (
      <div style={{ minHeight: '100vh', background: '#f6f7fb' }}>
        <header style={{ background: '#fff', borderBottom: '1px solid #e3e8f2', padding: '14px 24px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <Link to="/" className="flex items-center gap-2" style={{ fontFamily: 'var(--font-display)', fontWeight: 800, fontSize: '1.1rem' }}>
            <div className="brand-mark">M</div> Mr.Career 2.0
          </Link>
          <div className="flex gap-2">
            <Link to="/login?role=student" className="btn btn-primary btn-sm">Sign In to Book</Link>
          </div>
        </header>
        {inner}
      </div>
    );
  }
  return inner;
}
