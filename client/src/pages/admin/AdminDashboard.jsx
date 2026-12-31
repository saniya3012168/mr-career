import React, { useEffect, useState } from 'react';
import {
  ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid,
} from 'recharts';
import {
  Users, Briefcase, CalendarCheck, IndianRupee, Download, Plus, Lock, ShieldCheck, Search,
} from 'lucide-react';
import { api, getToken } from '../../lib/api';
import { useAuth } from '../../context/AuthContext';
import { Loader, Modal, StatusPill } from '../../components/common/UI';
import { formatINR, formatDateTime } from '../../lib/format';

export default function AdminDashboard() {
  const { toast } = useAuth();
  const [tab, setTab] = useState('overview'); // overview | students | consultants | bookings | batches
  const [overview, setOverview] = useState(null);
  const [students, setStudents] = useState([]);
  const [consultants, setConsultants] = useState([]);
  const [bookings, setBookings] = useState([]);
  const [batches, setBatches] = useState([]);
  const [searchQ, setSearchQ] = useState('');
  const [addOpen, setAddOpen] = useState(false);
  const [batchOpen, setBatchOpen] = useState(false);

  const [newC, setNewC] = useState({
    name: '', email: '', title: '', experience_years: 6, rate_per_min: 30,
    slot_price_30m: 549, commission_pct: 20, specializations: 'Career Guidance, Mock Interviews',
  });
  const [newBatch, setNewBatch] = useState({ name: '', department: 'Computer Engineering' });

  const loadAll = () =>
    Promise.all([
      api('/api/admin/overview'),
      api('/api/admin/students'),
      api('/api/admin/consultants'),
      api('/api/admin/appointments'),
      api('/api/batches'),
    ]).then(([ov, st, co, ap, ba]) => {
      setOverview(ov);
      setStudents(st.students || []);
      setConsultants(co.consultants || []);
      setBookings(ap.appointments || []);
      setBatches(ba.batches || []);
    });

  useEffect(() => { loadAll(); }, []);

  const handleAddConsultant = async (e) => {
    e.preventDefault();
    try {
      await api('/api/admin/consultants', { method: 'POST', body: newC });
      toast(`Added consultant ${newC.name}! Default login: Consult@123`, 'success');
      setAddOpen(false);
      setNewC({ name: '', email: '', title: '', experience_years: 6, rate_per_min: 30, slot_price_30m: 549, commission_pct: 20, specializations: 'Career Guidance, Mock Interviews' });
      loadAll();
    } catch (err) {
      toast(err.message, 'error');
    }
  };

  const toggleConsultantActive = async (c) => {
    try {
      await api(`/api/admin/consultants/${c.id}`, { method: 'PATCH', body: { is_active: !c.is_active } });
      toast(`${c.name} marked ${!c.is_active ? 'active' : 'inactive'}`, 'success');
      loadAll();
    } catch (err) {
      toast(err.message, 'error');
    }
  };

  const handleCreateBatch = async (e) => {
    e.preventDefault();
    try {
      const res = await api('/api/batches', { method: 'POST', body: newBatch });
      toast(`Batch created! Join code: ${res.join_code}`, 'success');
      setBatchOpen(false);
      setNewBatch({ name: '', department: 'Computer Engineering' });
      loadAll();
    } catch (err) {
      toast(err.message, 'error');
    }
  };

  const updateBookingStatus = async (aptId, status) => {
    try {
      await api(`/api/admin/appointments/${aptId}`, { method: 'PATCH', body: { status } });
      toast(`Booking marked ${status}`, 'success');
      loadAll();
    } catch (err) {
      toast(err.message, 'error');
    }
  };

  const downloadCSV = async () => {
    try {
      const res = await fetch('/api/admin/export/students.csv', {
        headers: { Authorization: `Bearer ${getToken()}` },
      });
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'mrcareer_students_report.csv';
      a.click();
      URL.revokeObjectURL(url);
      toast('CSV report downloaded!', 'success');
    } catch {
      toast('Failed to export CSV.', 'error');
    }
  };

  if (!overview) return <Loader text="Loading agency console…" />;
  const { kpis } = overview;

  const filteredStudents = students.filter(
    (s) => !searchQ || (s.name || '').toLowerCase().includes(searchQ.toLowerCase()) || (s.email || '').toLowerCase().includes(searchQ.toLowerCase()) || (s.target_role || '').toLowerCase().includes(searchQ.toLowerCase())
  );

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>Agency Owner Console</h1>
          <p style={{ marginTop: 4 }}>Manage consultants, rates, bookings, placement cohorts, and student readiness analytics.</p>
        </div>
        <div className="flex gap-2 flex-wrap">
          <button className="btn btn-secondary btn-sm" onClick={downloadCSV}><Download size={14} /> Export Students CSV</button>
          <button className="btn btn-primary btn-sm" onClick={() => setAddOpen(true)}><Plus size={14} /> Add Consultant</button>
        </div>
      </div>

      {/* KPI Row */}
      <div className="grid grid-4 mb-4">
        <div className="card"><div className="stat-label flex items-center gap-1"><Users size={12} /> Students</div><div className="stat-value mono mt-1">{kpis.total_students}</div><div style={{ fontSize: '0.76rem', color: '#64748b', marginTop: 4 }}>Avg Score: <strong>{kpis.avg_skill_score}/900</strong></div></div>
        <div className="card"><div className="stat-label flex items-center gap-1"><Briefcase size={12} /> Consultants</div><div className="stat-value mono mt-1">{kpis.total_consultants}</div><div style={{ fontSize: '0.76rem', color: '#059669', marginTop: 4 }}>{kpis.online_consultants} online right now</div></div>
        <div className="card"><div className="stat-label flex items-center gap-1"><CalendarCheck size={12} /> Total Bookings</div><div className="stat-value mono mt-1">{kpis.total_appointments}</div><div style={{ fontSize: '0.76rem', color: '#64748b', marginTop: 4 }}>{kpis.completed_appointments} completed</div></div>
        <div className="card"><div className="stat-label flex items-center gap-1"><IndianRupee size={12} /> Agency Revenue</div><div className="stat-value mono mt-1" style={{ color: '#059669' }}>{formatINR(kpis.agency_commission_revenue)}</div><div style={{ fontSize: '0.76rem', color: '#64748b', marginTop: 4 }}>GMV: {formatINR(kpis.gross_booking_volume)}</div></div>
      </div>

      {/* Sub-navigation Tabs */}
      <div className="tabs mb-4">
        {[
          { k: 'overview', label: 'Analytics Overview' },
          { k: 'students', label: `Students (${students.length})` },
          { k: 'consultants', label: `Employees / Consultants (${consultants.length})` },
          { k: 'bookings', label: `Bookings (${bookings.length})` },
          { k: 'batches', label: `Batches (${batches.length})` },
        ].map((t) => (
          <button key={t.k} className={`tab-btn ${tab === t.k ? 'active' : ''}`} onClick={() => setTab(t.k)}>{t.label}</button>
        ))}
      </div>

      {tab === 'overview' && (
        <div className="grid grid-2">
          <div className="card">
            <h3 className="mb-3">Student Score Distribution (/900)</h3>
            <div style={{ width: '100%', height: 250 }}>
              <ResponsiveContainer>
                <BarChart data={overview.score_histogram}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" vertical={false} />
                  <XAxis dataKey="range" tick={{ fontSize: 11 }} />
                  <YAxis allowDecimals={false} />
                  <Tooltip />
                  <Bar dataKey="count" fill="#2563eb" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
          <div className="card">
            <h3 className="mb-3">Top Missing Skills Across Cohort</h3>
            <div style={{ width: '100%', height: 250 }}>
              <ResponsiveContainer>
                <BarChart data={overview.top_missing_skills} layout="vertical" margin={{ left: 40 }}>
                  <XAxis type="number" domain={[0, 100]} unit="%" tick={{ fontSize: 11 }} />
                  <YAxis type="category" dataKey="skill" tick={{ fontSize: 11 }} width={100} />
                  <Tooltip formatter={(v) => [`${v}% lacking`, 'Cohort gap']} />
                  <Bar dataKey="pct_lacking" name="Students lacking" fill="#dc2626" radius={[0, 6, 6, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      )}

      {tab === 'students' && (
        <div className="card">
          <div className="flex justify-between items-center flex-wrap gap-3 mb-3">
            <div className="flex items-center gap-2">
              <Search size={16} color="#64748b" />
              <input className="input" style={{ width: 260 }} placeholder="Search student, email, or role…" value={searchQ} onChange={(e) => setSearchQ(e.target.value)} />
            </div>
            <span className="badge badge-emerald" style={{ padding: '6px 10px' }}>
              <Lock size={12} /> Privacy enforced: Resumes &amp; interview transcripts hidden
            </span>
          </div>
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr><th>Student</th><th>Target Role</th><th>Edu / Exp</th><th>Score /900</th><th>Verified</th><th>Quizzes</th><th>Code</th><th>Interviews</th></tr>
              </thead>
              <tbody>
                {filteredStudents.map((s) => (
                  <tr key={s.user_id}>
                    <td><strong>{s.name}</strong><div style={{ fontSize: '0.75rem', color: '#64748b' }}>{s.email} · {s.city}</div></td>
                    <td>{s.target_role || '—'}</td>
                    <td>{s.education} · {s.experience_years}y</td>
                    <td><span className={`mono badge ${(s.skill_score || 0) >= 600 ? 'badge-emerald' : (s.skill_score || 0) >= 400 ? 'badge-primary' : 'badge-crimson'}`}>{Math.round(s.skill_score || 0)}</span></td>
                    <td className="mono">{s.verified_count}/{s.skills_count}</td>
                    <td className="mono">{s.quizzes_passed}</td>
                    <td className="mono">{s.codes_solved}</td>
                    <td className="mono">{s.interviews_done}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {tab === 'consultants' && (
        <div className="card">
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr><th>Consultant</th><th>Status</th><th>Rate / Min</th><th>30m Slot</th><th>Commission</th><th>Sessions</th><th>Rating</th><th>Action</th></tr>
              </thead>
              <tbody>
                {consultants.map((c) => (
                  <tr key={c.id}>
                    <td>
                      <div className="flex items-center gap-2">
                        <img src={c.avatar_url} alt={c.name} className="consultant-avatar" style={{ width: 38, height: 38, borderRadius: 10 }} />
                        <div><strong>{c.name}</strong><div style={{ fontSize: '0.74rem', color: '#64748b' }}>{c.title}</div></div>
                      </div>
                    </td>
                    <td><StatusPill status={c.is_active ? c.status : 'inactive'} /></td>
                    <td className="mono">{formatINR(c.rate_per_min)}</td>
                    <td className="mono">{formatINR(c.slot_price_30m)}</td>
                    <td className="mono">{c.commission_pct}%</td>
                    <td className="mono">{c.total_sessions}</td>
                    <td className="mono" style={{ color: '#d97706', fontWeight: 700 }}>★ {c.rating_avg}</td>
                    <td>
                      <button className="btn btn-secondary btn-sm" onClick={() => toggleConsultantActive(c)}>
                        {c.is_active ? 'Deactivate' : 'Activate'}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {tab === 'bookings' && (
        <div className="card">
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr><th>Student</th><th>Consultant</th><th>Mode</th><th>Date</th><th>Amount</th><th>Fee</th><th>Status</th><th>Update</th></tr>
              </thead>
              <tbody>
                {bookings.map((b) => (
                  <tr key={b.id}>
                    <td><strong>{b.student_name}</strong></td>
                    <td>{b.consultant_name}</td>
                    <td><span className="badge badge-neutral" style={{ textTransform: 'capitalize' }}>{b.mode} · {b.booking_type}</span></td>
                    <td style={{ fontSize: '0.78rem', whiteSpace: 'nowrap' }}>{formatDateTime(b.scheduled_at || b.created_at)}</td>
                    <td className="mono">{formatINR(b.amount)}</td>
                    <td className="mono" style={{ color: '#059669', fontWeight: 600 }}>{formatINR(b.agency_fee)}</td>
                    <td><StatusPill status={b.status} /></td>
                    <td>
                      <select className="select" style={{ width: 'auto', padding: '4px 8px', fontSize: '0.78rem' }} value={b.status} onChange={(e) => updateBookingStatus(b.id, e.target.value)}>
                        {['pending', 'confirmed', 'live', 'completed', 'cancelled'].map((s) => <option key={s} value={s}>{s}</option>)}
                      </select>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {tab === 'batches' && (
        <div className="card">
          <div className="flex justify-between items-center mb-3">
            <h3>Placement Batches (F9)</h3>
            <button className="btn btn-primary btn-sm" onClick={() => setBatchOpen(true)}><Plus size={14} /> Create Batch</button>
          </div>
          <div className="grid grid-3">
            {batches.map((b) => (
              <div key={b.id} className="card card-tight" style={{ background: '#f8fafc' }}>
                <div className="flex justify-between items-start">
                  <strong>{b.name}</strong>
                  <span className="mono badge badge-primary">{b.join_code}</span>
                </div>
                <div style={{ fontSize: '0.78rem', color: '#64748b', marginTop: 6 }}>{b.department} · {b.members_count} opted-in students</div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Add Consultant Modal */}
      <Modal open={addOpen} onClose={() => setAddOpen(false)} title="Add Agency Consultant / Employee">
        <form onSubmit={handleAddConsultant} className="flex-col gap-3">
          <div className="grid grid-2">
            <div className="field"><label>Full Name</label><input className="input" required value={newC.name} onChange={(e) => setNewC({ ...newC, name: e.target.value })} /></div>
            <div className="field"><label>Email</label><input type="email" className="input" required value={newC.email} onChange={(e) => setNewC({ ...newC, email: e.target.value })} /></div>
          </div>
          <div className="field"><label>Title / Role</label><input className="input" required placeholder="e.g., Senior Cloud Architect" value={newC.title} onChange={(e) => setNewC({ ...newC, title: e.target.value })} /></div>
          <div className="field"><label>Specializations (comma separated)</label><input className="input" value={newC.specializations} onChange={(e) => setNewC({ ...newC, specializations: e.target.value })} /></div>
          <div className="grid grid-3">
            <div className="field"><label>Exp (yrs)</label><input type="number" className="input" value={newC.experience_years} onChange={(e) => setNewC({ ...newC, experience_years: e.target.value })} /></div>
            <div className="field"><label>Rate (₹/min)</label><input type="number" className="input" value={newC.rate_per_min} onChange={(e) => setNewC({ ...newC, rate_per_min: e.target.value })} /></div>
            <div className="field"><label>Commission %</label><input type="number" className="input" value={newC.commission_pct} onChange={(e) => setNewC({ ...newC, commission_pct: e.target.value })} /></div>
          </div>
          <div style={{ fontSize: '0.78rem', color: '#64748b' }}>
            <ShieldCheck size={13} style={{ verticalAlign: 'middle' }} /> Consultant login is automatically created with default password <code className="mono">Consult@123</code>.
          </div>
          <button type="submit" className="btn btn-primary">Create Consultant Account</button>
        </form>
      </Modal>

      {/* Create Batch Modal */}
      <Modal open={batchOpen} onClose={() => setBatchOpen(false)} title="Create Placement Batch">
        <form onSubmit={handleCreateBatch} className="flex-col gap-3">
          <div className="field"><label>Batch Name</label><input className="input" required placeholder="e.g., CSE 2027 Cohort B" value={newBatch.name} onChange={(e) => setNewBatch({ ...newBatch, name: e.target.value })} /></div>
          <div className="field"><label>Department</label><input className="input" value={newBatch.department} onChange={(e) => setNewBatch({ ...newBatch, department: e.target.value })} /></div>
          <button type="submit" className="btn btn-primary">Create Batch &amp; Generate Code</button>
        </form>
      </Modal>
    </div>
  );
}
