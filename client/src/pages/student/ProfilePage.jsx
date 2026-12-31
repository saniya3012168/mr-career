import React, { useEffect, useState } from 'react';
import { Award, Save, Users, CheckCircle2 } from 'lucide-react';
import { api } from '../../lib/api';
import { useAuth } from '../../context/AuthContext';
import { Loader } from '../../components/common/UI';

export default function ProfilePage() {
  const { user, refreshMe, toast } = useAuth();
  const [form, setForm] = useState(null);
  const [badges, setBadges] = useState([]);
  const [batches, setBatches] = useState([]);
  const [joinCode, setJoinCode] = useState('');
  const [shareScores, setShareScores] = useState(true);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    Promise.all([api('/api/profile/me'), api('/api/batches')]).then(([p, b]) => {
      setForm(p.profile || {});
      setBadges(p.badges || []);
      setBatches(b.batches || []);
    });
  }, []);

  if (!form) return <Loader />;

  const save = async (e) => {
    e.preventDefault();
    setSaving(true);
    try {
      await api('/api/profile/me', { method: 'PUT', body: form });
      await refreshMe();
      toast('Profile saved and Skill Score updated!', 'success');
    } catch (err) {
      toast(err.message, 'error');
    } finally {
      setSaving(false);
    }
  };

  const handleJoinBatch = async () => {
    if (!joinCode.trim()) return;
    try {
      const res = await api('/api/batches/join', { method: 'POST', body: { join_code: joinCode, share_scores: shareScores } });
      toast(`Joined batch: ${res.batch.name}`, 'success');
      setJoinCode('');
      const b = await api('/api/batches');
      setBatches(b.batches || []);
    } catch (err) {
      toast(err.message, 'error');
    }
  };

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>My Profile &amp; Settings</h1>
          <p style={{ marginTop: 4 }}>Role: <strong style={{ textTransform: 'capitalize' }}>{user?.role}</strong> · {user?.email}</p>
        </div>
      </div>

      <div className="grid grid-main-side">
        <form className="card flex-col gap-3" onSubmit={save}>
          <h3>Personal &amp; Career Details</h3>
          <div className="grid grid-2">
            <div className="field"><label>Full Name</label><input className="input" value={form.name || ''} onChange={(e) => setForm({ ...form, name: e.target.value })} /></div>
            <div className="field"><label>Phone</label><input className="input" value={form.phone || ''} onChange={(e) => setForm({ ...form, phone: e.target.value })} /></div>
            <div className="field"><label>City</label><input className="input" value={form.city || ''} onChange={(e) => setForm({ ...form, city: e.target.value })} /></div>
            <div className="field">
              <label>Highest Education</label>
              <select className="select" value={form.education || 'UG'} onChange={(e) => setForm({ ...form, education: e.target.value })}>
                <option value="Diploma">Diploma (30 pts)</option>
                <option value="UG">UG / B.Tech (45 pts)</option>
                <option value="PG">PG / M.Tech / MBA (60 pts)</option>
              </select>
            </div>
            <div className="field"><label>Experience (Years)</label><input type="number" step="0.5" min="0" max="40" className="input" value={form.experience_years ?? 0} onChange={(e) => setForm({ ...form, experience_years: e.target.value })} /></div>
            <div className="field"><label>Certifications / Projects Count</label><input type="number" min="0" max="30" className="input" value={form.certifications_count ?? 0} onChange={(e) => setForm({ ...form, certifications_count: e.target.value })} /></div>
          </div>
          <div className="field"><label>Career Interests</label><input className="input" value={form.interests || ''} onChange={(e) => setForm({ ...form, interests: e.target.value })} /></div>
          <div className="field"><label>Short Bio</label><textarea className="textarea" value={form.bio || ''} onChange={(e) => setForm({ ...form, bio: e.target.value })} /></div>
          {user?.role === 'student' && (
            <label className="flex items-center gap-2" style={{ fontSize: '0.86rem', cursor: 'pointer' }}>
              <input type="checkbox" checked={Boolean(form.opt_in_leaderboard)} onChange={(e) => setForm({ ...form, opt_in_leaderboard: e.target.checked })} />
              Show my first name &amp; Skill Score on the anonymous opt-in leaderboard
            </label>
          )}
          <button type="submit" className="btn btn-primary" disabled={saving}><Save size={15} /> {saving ? 'Saving…' : 'Save Profile'}</button>
        </form>

        <div className="flex-col gap-4">
          {user?.role === 'student' && (
            <>
              <div className="card">
                <h3 className="mb-3 flex items-center gap-2"><Award size={18} color="#d97706" /> Earned Badges ({badges.length})</h3>
                {badges.length === 0 ? (
                  <p style={{ fontSize: '0.85rem' }}>Complete quizzes, coding problems, or mock interviews to unlock badges.</p>
                ) : (
                  <div className="flex flex-wrap gap-2">
                    {badges.map((b) => <span key={b.code} className="badge badge-amber" style={{ padding: '6px 10px' }}>{b.name}</span>)}
                  </div>
                )}
              </div>

              <div className="card flex-col gap-3">
                <h3 className="flex items-center gap-2"><Users size={18} color="#2563eb" /> Placement Batch (F9)</h3>
                <p style={{ fontSize: '0.82rem' }}>Join your college/agency cohort with code (demo: <code className="mono">MRC2027</code>). Only aggregate scores are shared—never resumes or interview answers.</p>
                <div className="flex gap-2">
                  <input className="input mono" placeholder="Enter join code" value={joinCode} onChange={(e) => setJoinCode(e.target.value.toUpperCase())} />
                  <button className="btn btn-dark" onClick={handleJoinBatch}>Join</button>
                </div>
                <label className="flex items-center gap-2" style={{ fontSize: '0.8rem' }}>
                  <input type="checkbox" checked={shareScores} onChange={(e) => setShareScores(e.target.checked)} /> Consent to share aggregate Skill Score
                </label>
                {batches.map((b) => (
                  <div key={b.id} className="flex items-center gap-2" style={{ fontSize: '0.84rem', padding: '8px 10px', background: '#ecfdf5', borderRadius: 9 }}>
                    <CheckCircle2 size={14} color="#059669" /> <strong>{b.name}</strong> ({b.join_code})
                  </div>
                ))}
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
