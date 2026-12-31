import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { CalendarCheck, IndianRupee, Star, ArrowRight, Save } from 'lucide-react';
import { api } from '../../lib/api';
import { useAuth } from '../../context/AuthContext';
import { Loader, StatusPill } from '../../components/common/UI';
import { formatINR, formatDateTime } from '../../lib/format';

export default function ConsultantDashboard() {
  const { toast } = useAuth();
  const [data, setData] = useState(null);
  const [bio, setBio] = useState('');
  const [rate, setRate] = useState(25);
  const [slot30, setSlot30] = useState(499);
  const [saving, setSaving] = useState(false);

  const load = () =>
    api('/api/consultant/dashboard').then((d) => {
      setData(d);
      setBio(d.consultant.bio || '');
      setRate(d.consultant.rate_per_min);
      setSlot30(d.consultant.slot_price_30m);
    });

  useEffect(() => { load(); }, []);

  const changeStatus = async (status) => {
    try {
      await api('/api/consultant/status', { method: 'PATCH', body: { status } });
      toast(`Status updated to ${status.toUpperCase()}`, 'success');
      load();
    } catch (err) {
      toast(err.message, 'error');
    }
  };

  const saveRates = async () => {
    setSaving(true);
    try {
      await api('/api/consultant/profile', {
        method: 'PUT',
        body: { bio, rate_per_min: Number(rate), slot_price_30m: Number(slot30), slot_price_15m: Math.round(Number(slot30) * 0.6), slot_price_60m: Math.round(Number(slot30) * 1.8) },
      });
      toast('Profile & rates updated!', 'success');
      load();
    } catch (err) {
      toast(err.message, 'error');
    } finally {
      setSaving(false);
    }
  };

  if (!data) return <Loader text="Loading consultant workspace…" />;
  const { consultant: c, stats, appointments } = data;

  return (
    <div>
      <div className="page-header">
        <div className="flex items-center gap-3">
          <img src={c.avatar_url} alt={c.name} className="consultant-avatar" />
          <div>
            <h1>{c.name}</h1>
            <p>{c.title}</p>
          </div>
        </div>
        <div className="flex items-center gap-2 flex-wrap">
          <span style={{ fontSize: '0.8rem', fontWeight: 600, color: '#64748b' }}>Live Presence:</span>
          {['online', 'busy', 'offline'].map((st) => (
            <button
              key={st}
              className={`btn btn-sm ${c.status === st ? (st === 'online' ? 'btn-emerald' : st === 'busy' ? 'btn-dark' : 'btn-secondary') : 'btn-ghost'}`}
              style={{ textTransform: 'capitalize' }}
              onClick={() => changeStatus(st)}
            >
              {st}
            </button>
          ))}
        </div>
      </div>

      <div className="grid grid-4 mb-4">
        <div className="card"><div className="stat-label">Upcoming / Live</div><div className="stat-value mono">{stats.upcoming_count}</div></div>
        <div className="card"><div className="stat-label">Completed Sessions</div><div className="stat-value mono">{stats.completed_count}</div></div>
        <div className="card"><div className="stat-label">Net Earnings</div><div className="stat-value mono" style={{ color: '#059669' }}>{formatINR(stats.net_earnings)}</div><p style={{ fontSize: '0.74rem', marginTop: 2 }}>after {c.commission_pct}% agency fee</p></div>
        <div className="card"><div className="stat-label">Rating</div><div className="stat-value mono" style={{ color: '#d97706', display: 'flex', alignItems: 'center', gap: 6 }}><Star size={20} fill="#d97706" /> {c.rating_avg}</div></div>
      </div>

      <div className="grid grid-main-side">
        <div className="card">
          <h3 className="mb-3 flex items-center gap-2"><CalendarCheck size={18} color="#2563eb" /> Assigned Client Sessions</h3>
          <div className="flex-col gap-2">
            {appointments.length === 0 ? (
              <p style={{ fontSize: '0.88rem' }}>No bookings yet. Keep your status Online to receive instant connects!</p>
            ) : appointments.map((a) => (
              <div key={a.id} className="flex justify-between items-center flex-wrap gap-2" style={{ padding: 12, borderRadius: 12, background: '#f8fafc', border: '1px solid #e3e8f2' }}>
                <div>
                  <div className="flex items-center gap-2">
                    <strong>{a.student_name || 'Student'}</strong>
                    <StatusPill status={a.status} />
                    <span className="badge badge-neutral">{a.mode}</span>
                  </div>
                  <div style={{ fontSize: '0.82rem', color: '#334155', marginTop: 2 }}>{a.topic}</div>
                  <div style={{ fontSize: '0.74rem', color: '#64748b' }}>
                    Score Brief: <strong>{a.career_brief?.skill_score ?? '—'}/900</strong> · {formatDateTime(a.scheduled_at || a.created_at)}
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <span className="mono badge badge-emerald"><IndianRupee size={11} /> {formatINR(a.net_earning)}</span>
                  <Link to={`/session/${a.id}`} className="btn btn-primary btn-sm">Open Room <ArrowRight size={13} /></Link>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="card flex-col gap-3">
          <h3>My Pricing &amp; Bio</h3>
          <div className="field"><label>Per-Minute Instant Rate (₹)</label><input type="number" className="input mono" value={rate} onChange={(e) => setRate(e.target.value)} /></div>
          <div className="field"><label>30-Min Scheduled Slot (₹)</label><input type="number" className="input mono" value={slot30} onChange={(e) => setSlot30(e.target.value)} /></div>
          <div className="field"><label>Mentor Bio</label><textarea className="textarea" value={bio} onChange={(e) => setBio(e.target.value)} /></div>
          <button className="btn btn-dark" onClick={saveRates} disabled={saving}><Save size={15} /> {saving ? 'Saving…' : 'Save Updates'}</button>
        </div>
      </div>
    </div>
  );
}
