import React, { useEffect, useState } from 'react';
import { MapPin, Briefcase, ExternalLink, Search, BookOpen, Star } from 'lucide-react';
import { api } from '../../lib/api';
import { Loader } from '../../components/common/UI';

export function JobsPage() {
  const [data, setData] = useState(null);
  const [loc, setLoc] = useState('');
  const [exp, setExp] = useState('');
  const [q, setQ] = useState('');
  const [loading, setLoading] = useState(true);

  const load = (params = '') => {
    setLoading(true);
    api(`/api/jobs/recommend${params}`).then(setData).finally(() => setLoading(false));
  };

  useEffect(() => { load(''); }, []);

  const applyFilters = () => {
    const p = new URLSearchParams();
    if (loc) p.set('location', loc);
    if (exp) p.set('experience', exp);
    if (q) p.set('q', q);
    load(p.toString() ? `?${p.toString()}` : '');
  };

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>Matched Job Openings</h1>
          <p style={{ marginTop: 4 }}>50 India-focused roles ranked against your skill profile.</p>
        </div>
      </div>
      <div className="card card-tight mb-4 flex flex-wrap gap-2 items-center">
        <div style={{ position: 'relative', flex: '1 1 200px' }}>
          <input className="input" placeholder="Search role or company…" value={q} onChange={(e) => setQ(e.target.value)} onKeyDown={(e) => e.key === 'Enter' && applyFilters()} />
        </div>
        <select className="select" style={{ width: 'auto' }} value={loc} onChange={(e) => setLoc(e.target.value)}>
          <option value="">All Locations</option>
          {(data?.locations || []).map((l) => <option key={l} value={l}>{l}</option>)}
        </select>
        <select className="select" style={{ width: 'auto' }} value={exp} onChange={(e) => setExp(e.target.value)}>
          <option value="">All Experience</option>
          {(data?.experience_levels || []).map((e) => <option key={e} value={e}>{e}</option>)}
        </select>
        <button className="btn btn-primary" onClick={applyFilters}><Search size={15} /> Filter</button>
      </div>

      {loading ? <Loader /> : (
        <div className="grid grid-2">
          {(data?.jobs || []).map((j) => (
            <div key={j.id} className="card card-hover flex-col gap-3">
              <div className="flex justify-between items-start gap-2">
                <div>
                  <h3>{j.title}</h3>
                  <div className="flex items-center gap-3 mt-1" style={{ fontSize: '0.82rem', color: '#475569' }}>
                    <span className="flex items-center gap-1"><Briefcase size={13} /> {j.company}</span>
                    <span className="flex items-center gap-1"><MapPin size={13} /> {j.location}</span>
                  </div>
                </div>
                <span className={`mono badge ${j.match_pct >= 65 ? 'badge-emerald' : 'badge-primary'}`}>{j.match_pct}% match</span>
              </div>
              <p style={{ fontSize: '0.84rem' }}>{j.description}</p>
              <div className="flex flex-wrap gap-1">
                {j.matched_skills.map((s) => <span key={s} className="badge badge-emerald">{s}</span>)}
                {j.missing_skills.slice(0, 3).map((s) => <span key={s} className="badge badge-crimson">Missing: {s}</span>)}
              </div>
              <div className="flex justify-between items-center" style={{ marginTop: 'auto', paddingTop: 10, borderTop: '1px solid #eef2f7' }}>
                <span style={{ fontSize: '0.82rem', fontWeight: 700 }}>{j.salary_range} · {j.experience_level}</span>
                <a href={j.apply_url} target="_blank" rel="noreferrer" className="btn btn-secondary btn-sm">Apply <ExternalLink size={13} /></a>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export function LearningPage() {
  const [data, setData] = useState(null);
  const [filter, setFilter] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api('/api/learning').then(setData).finally(() => setLoading(false));
  }, []);

  if (loading) return <Loader />;
  const items = (data?.resources || []).filter((r) => !filter || r.skill_name.toLowerCase().includes(filter.toLowerCase()) || r.title.toLowerCase().includes(filter.toLowerCase()));

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>Curated Learning Path</h1>
          <p style={{ marginTop: 4 }}>Gap-closing resources prioritized automatically for your target role.</p>
        </div>
        <input className="input" style={{ maxWidth: 260 }} placeholder="Filter by skill…" value={filter} onChange={(e) => setFilter(e.target.value)} />
      </div>
      <div className="grid grid-3">
        {items.map((r) => (
          <div key={r.id} className="card card-hover flex-col gap-2">
            <div className="flex justify-between items-center">
              <span className="badge badge-neutral">{r.skill_name}</span>
              {r.is_gap_priority && <span className="badge badge-amber"><Star size={11} /> Priority Gap</span>}
            </div>
            <h3 style={{ fontSize: '0.96rem', marginTop: 4 }}>{r.title}</h3>
            <div style={{ fontSize: '0.78rem', color: '#64748b' }}>{r.provider} · {r.level} · {r.duration}</div>
            <a href={r.url} target="_blank" rel="noreferrer" className="btn btn-secondary btn-sm" style={{ marginTop: 'auto' }}>
              <BookOpen size={14} /> Open Course <ExternalLink size={12} />
            </a>
          </div>
        ))}
      </div>
    </div>
  );
}
