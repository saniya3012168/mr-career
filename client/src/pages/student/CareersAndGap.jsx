import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, Cell } from 'recharts';
import { CheckCircle2, Target, ArrowRight } from 'lucide-react';
import { api } from '../../lib/api';
import { useAuth } from '../../context/AuthContext';
import { Loader } from '../../components/common/UI';

export function CareerRoles() {
  const { toast } = useAuth();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  const load = () => api('/api/careers/recommend').then(setData).finally(() => setLoading(false));
  useEffect(() => { load(); }, []);

  const selectRole = async (oid, title) => {
    try {
      const res = await api('/api/careers/select', { method: 'POST', body: { occupation_id: oid } });
      toast(`Target role set to ${title}! Score updated: ${res.score.total}/900`, 'success');
      load();
    } catch (err) {
      toast(err.message, 'error');
    }
  };

  if (loading) return <Loader />;
  return (
    <div>
      <div className="page-header">
        <div>
          <h1>Recommended Career Roles</h1>
          <p style={{ marginTop: 4 }}>Ranked via TF-IDF cosine similarity between your skills and 20 industry role profiles.</p>
        </div>
        <Link to="/skill-gap" className="btn btn-secondary"><Target size={15} /> View Target Skill Gap</Link>
      </div>
      <div className="grid grid-3">
        {(data?.careers || []).map((c) => {
          const isTarget = data.target_occupation_id === c.id;
          return (
            <div key={c.id} className="card card-hover flex-col gap-3" style={{ borderColor: isTarget ? '#2563eb' : undefined }}>
              <div className="flex justify-between items-start gap-2">
                <div>
                  <span className="badge badge-neutral">{c.category}</span>
                  <h3 style={{ marginTop: 8 }}>{c.title}</h3>
                </div>
                <span className="mono badge badge-primary" style={{ fontSize: '0.88rem' }}>{c.match_pct}%</span>
              </div>
              <p style={{ fontSize: '0.84rem' }}>{c.description}</p>
              <div style={{ fontSize: '0.8rem', fontWeight: 700, color: '#059669' }}>Avg Salary: {c.avg_salary_lpa}</div>
              <div className="progress-track"><div className="progress-fill" style={{ width: `${c.match_pct}%`, background: '#2563eb' }} /></div>
              <div className="flex flex-wrap gap-1">
                {c.matched_skills.slice(0, 4).map((s) => <span key={s} className="badge badge-emerald">{s}</span>)}
                {c.missing_skills.slice(0, 2).map((s) => <span key={s} className="badge badge-crimson">-{s}</span>)}
              </div>
              <button
                className={`btn btn-sm mt-auto ${isTarget ? 'btn-emerald' : 'btn-dark'}`}
                onClick={() => selectRole(c.id, c.title)}
                style={{ marginTop: 'auto' }}
              >
                {isTarget ? <><CheckCircle2 size={14} /> Active Target Role</> : 'Select This Role'}
              </button>
            </div>
          );
        })}
      </div>
    </div>
  );
}

export function SkillGap() {
  const [gap, setGap] = useState(null);
  const [roles, setRoles] = useState([]);
  const [selectedId, setSelectedId] = useState('');
  const [loading, setLoading] = useState(true);

  const load = (id) => {
    setLoading(true);
    api(id ? `/api/gap/${id}` : '/api/gap')
      .then((d) => { setGap(d); setSelectedId(d.occupation?.id || ''); })
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    api('/api/careers/recommend').then((r) => setRoles(r.all_careers || []));
    load('');
  }, []);

  if (loading || !gap) return <Loader />;

  const chartData = [
    { name: 'Matched', count: gap.matched.length, fill: '#059669' },
    { name: 'Weak Level', count: gap.weak.length, fill: '#d97706' },
    { name: 'Missing', count: gap.missing.length, fill: '#dc2626' },
  ];

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>Skill Gap Analysis — {gap.occupation?.title}</h1>
          <p style={{ marginTop: 4 }}>Readiness Score: <strong style={{ color: '#2563eb' }}>{gap.readiness_pct}%</strong></p>
        </div>
        <select className="select" style={{ width: 'auto', minWidth: 220 }} value={selectedId} onChange={(e) => load(e.target.value)}>
          {roles.map((r) => <option key={r.id} value={r.id}>{r.title}</option>)}
        </select>
      </div>

      <div className="grid grid-main-side mb-4">
        <div className="card">
          <h3 className="mb-3">Gap Breakdown</h3>
          <div style={{ width: '100%', height: 220 }}>
            <ResponsiveContainer>
              <BarChart data={chartData}>
                <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                <YAxis allowDecimals={false} />
                <Tooltip />
                <Bar dataKey="count" radius={[8, 8, 0, 0]}>
                  {chartData.map((entry) => <Cell key={entry.name} fill={entry.fill} />)}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
        <div className="card">
          <h3 className="mb-2">Suggested Learning Order</h3>
          <p style={{ fontSize: '0.82rem', marginBottom: 12 }}>Close high-weight gaps first for the fastest Skill Score gain.</p>
          <ol style={{ margin: 0, paddingLeft: 20, display: 'flex', flexDirection: 'column', gap: 6, fontWeight: 600 }}>
            {gap.learning_order.map((s) => <li key={s}>{s}</li>)}
          </ol>
          <Link to="/learning" className="btn btn-primary btn-sm mt-4">Open Curated Courses <ArrowRight size={14} /></Link>
        </div>
      </div>

      <div className="grid grid-3">
        <div className="card">
          <h3 style={{ color: '#059669' }} className="mb-3">Matched ({gap.matched.length})</h3>
          <div className="flex-col gap-2">
            {gap.matched.map((s) => (
              <div key={s.skill_id} className="flex justify-between items-center" style={{ padding: '8px 10px', borderRadius: 9, background: '#ecfdf5' }}>
                <span style={{ fontWeight: 600 }}>{s.name}</span>
                <span className="mono badge badge-emerald">L{s.user_level}/{s.required_level}</span>
              </div>
            ))}
          </div>
        </div>
        <div className="card">
          <h3 style={{ color: '#d97706' }} className="mb-3">Weak ({gap.weak.length})</h3>
          <div className="flex-col gap-2">
            {gap.weak.map((s) => (
              <div key={s.skill_id} className="flex justify-between items-center" style={{ padding: '8px 10px', borderRadius: 9, background: '#fffbeb' }}>
                <span style={{ fontWeight: 600 }}>{s.name}</span>
                <span className="mono badge badge-amber">L{s.user_level}→L{s.required_level}</span>
              </div>
            ))}
          </div>
        </div>
        <div className="card">
          <h3 style={{ color: '#dc2626' }} className="mb-3">Missing ({gap.missing.length})</h3>
          <div className="flex-col gap-2">
            {gap.missing.map((s) => (
              <div key={s.skill_id} className="flex justify-between items-center" style={{ padding: '8px 10px', borderRadius: 9, background: '#fef2f2' }}>
                <span style={{ fontWeight: 600 }}>{s.name}</span>
                <Link to="/quizzes" className="badge badge-crimson">Verify →</Link>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
