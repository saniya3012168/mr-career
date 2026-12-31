import React, { useEffect, useState } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { Star, ShieldCheck, Video, Phone, MessageSquare, Zap, Calendar, ArrowLeft, CheckCircle2 } from 'lucide-react';
import { api } from '../../lib/api';
import { useAuth } from '../../context/AuthContext';
import { Loader, StatusPill } from '../../components/common/UI';
import { formatINR, formatDate } from '../../lib/format';

export default function ConsultantProfile() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { user, wallet, refreshMe, toast } = useAuth();

  const [data, setData] = useState(null);
  const [bookingType, setBookingType] = useState('instant'); // instant | scheduled
  const [mode, setMode] = useState('chat');
  const [duration, setDuration] = useState(30);
  const [dateVal, setDateVal] = useState(() => {
    const d = new Date(Date.now() + 86400000);
    return d.toISOString().slice(0, 10);
  });
  const [timeSlot, setTimeSlot] = useState('16:00');
  const [topic, setTopic] = useState('Resume review, skill gaps & interview roadmap');
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    api(`/api/consultants/${id}`).then((d) => {
      setData(d);
      if (d.consultant.status === 'offline') setBookingType('scheduled');
    });
  }, [id]);

  if (!data) return <Loader />;
  const { consultant: c, reviews } = data;

  const estimatedCost =
    bookingType === 'instant'
      ? c.rate_per_min * 5
      : duration === 15 ? c.slot_price_15m : duration === 60 ? c.slot_price_60m : c.slot_price_30m;

  const handleBook = async () => {
    if (!user) {
      toast('Please sign in as a student to book a consultation.', 'info');
      navigate('/login?role=student');
      return;
    }
    setBusy(true);
    try {
      const scheduled_at = bookingType === 'scheduled' ? `${dateVal}T${timeSlot}:00Z` : undefined;
      const res = await api('/api/appointments/book', {
        method: 'POST',
        body: { consultant_id: c.id, booking_type: bookingType, mode, duration_min: duration, scheduled_at, topic },
      });
      await refreshMe();
      toast(bookingType === 'instant' ? 'Connected! Entering live session room…' : 'Appointment confirmed!', 'success');
      navigate(`/session/${res.appointment_id}`);
    } catch (err) {
      toast(err.message, 'error');
      if (err.status === 402) navigate('/wallet');
    } finally {
      setBusy(false);
    }
  };

  const SLOTS = ['10:00', '11:00', '12:00', '15:00', '16:00', '17:00', '18:00', '19:00'];

  return (
    <div style={{ maxWidth: user ? '100%' : 1120, margin: user ? 0 : '0 auto', padding: user ? 0 : '28px 24px' }}>
      <Link to="/consultants" className="btn btn-ghost btn-sm mb-3"><ArrowLeft size={15} /> All Consultants</Link>

      <div className="grid grid-main-side">
        {/* Left: Profile & Reviews */}
        <div className="flex-col gap-4">
          <div className="card">
            <div className="flex items-start gap-4 flex-wrap">
              <img src={c.avatar_url} alt={c.name} className="consultant-avatar-lg" />
              <div style={{ flex: 1, minWidth: 220 }}>
                <div className="flex items-center gap-2 flex-wrap">
                  <h1 style={{ fontSize: '1.65rem' }}>{c.name}</h1>
                  {c.is_verified && <span className="badge badge-primary"><ShieldCheck size={12} /> Verified Mentor</span>}
                  <StatusPill status={c.status} />
                </div>
                <p style={{ marginTop: 4, fontWeight: 500, color: '#334155' }}>{c.title}</p>
                <div className="flex flex-wrap gap-4 mt-3" style={{ fontSize: '0.84rem', color: '#475569' }}>
                  <span style={{ color: '#d97706', fontWeight: 700, display: 'inline-flex', alignItems: 'center', gap: 4 }}>
                    <Star size={15} fill="#d97706" /> {c.rating_avg} ({c.reviews_count} reviews)
                  </span>
                  <span><strong>{c.experience_years}</strong> yrs exp</span>
                  <span><strong>{c.total_sessions}</strong> sessions</span>
                </div>
                <div className="flex flex-wrap gap-1 mt-3">
                  {c.specializations.map((s) => <span key={s} className="badge badge-neutral">{s}</span>)}
                </div>
              </div>
            </div>
            <p style={{ marginTop: 18, lineHeight: 1.65 }}>{c.bio}</p>
            <div className="mt-3" style={{ fontSize: '0.84rem', color: '#475569' }}>
              <strong>Languages:</strong> {c.languages.join(', ')}
            </div>
          </div>

          {/* Student Reviews */}
          <div className="card">
            <h3 className="mb-3">Verified Student Reviews ({reviews.length})</h3>
            {reviews.length === 0 ? (
              <p style={{ fontSize: '0.86rem' }}>No reviews yet—be the first to mentor with {c.name.split(' ')[0]}.</p>
            ) : (
              <div className="flex-col gap-3">
                {reviews.map((rv) => (
                  <div key={rv.id} style={{ padding: 12, borderRadius: 10, background: '#f8fafc', border: '1px solid #eef2f7' }}>
                    <div className="flex justify-between items-center">
                      <strong>{rv.student_name}</strong>
                      <span style={{ fontSize: '0.78rem', color: '#d97706', fontWeight: 700 }}>
                        {'★'.repeat(rv.rating)} · <span style={{ color: '#64748b', fontWeight: 400 }}>{formatDate(rv.created_at)}</span>
                      </span>
                    </div>
                    {rv.comment && <p style={{ fontSize: '0.85rem', marginTop: 4 }}>{rv.comment}</p>}
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Right: Booking Widget (Both Instant & Scheduled!) */}
        <div className="card" style={{ alignSelf: 'start', position: 'sticky', top: 82 }}>
          <h3 className="mb-3">Book Session</h3>

          <div className="tabs mb-4" style={{ width: '100%', display: 'grid', gridTemplateColumns: '1fr 1fr' }}>
            <button
              type="button"
              className={`tab-btn ${bookingType === 'instant' ? 'active' : ''}`}
              style={{ justifyContent: 'center' }}
              disabled={c.status === 'offline'}
              onClick={() => setBookingType('instant')}
            >
              <Zap size={14} /> Instant ({formatINR(c.rate_per_min)}/m)
            </button>
            <button
              type="button"
              className={`tab-btn ${bookingType === 'scheduled' ? 'active' : ''}`}
              style={{ justifyContent: 'center' }}
              onClick={() => setBookingType('scheduled')}
            >
              <Calendar size={14} /> Schedule Slot
            </button>
          </div>

          <div className="field mb-3">
            <label>Session Mode</label>
            <div className="grid grid-3">
              {[{ k: 'chat', label: 'Chat', Icon: MessageSquare }, { k: 'audio', label: 'Voice', Icon: Phone }, { k: 'video', label: 'Video', Icon: Video }].map(({ k, label, Icon }) => (
                <button
                  key={k}
                  type="button"
                  onClick={() => setMode(k)}
                  className="btn btn-sm"
                  style={{
                    background: mode === k ? '#eff6ff' : '#fff',
                    borderColor: mode === k ? '#2563eb' : '#cbd5e1',
                    color: mode === k ? '#2563eb' : '#334155',
                  }}
                >
                  <Icon size={14} /> {label}
                </button>
              ))}
            </div>
          </div>

          {bookingType === 'scheduled' ? (
            <>
              <div className="field mb-3">
                <label>Duration</label>
                <div className="grid grid-3">
                  {[{ m: 15, p: c.slot_price_15m }, { m: 30, p: c.slot_price_30m }, { m: 60, p: c.slot_price_60m }].map(({ m, p }) => (
                    <button
                      key={m}
                      type="button"
                      onClick={() => setDuration(m)}
                      className="card card-tight"
                      style={{
                        padding: '8px 6px', textAlign: 'center', cursor: 'pointer',
                        borderColor: duration === m ? '#2563eb' : '#e3e8f2',
                        background: duration === m ? '#eff6ff' : '#fff',
                      }}
                    >
                      <div style={{ fontWeight: 700, fontSize: '0.84rem' }}>{m} min</div>
                      <div className="mono" style={{ fontSize: '0.76rem', color: '#059669' }}>{formatINR(p)}</div>
                    </button>
                  ))}
                </div>
              </div>
              <div className="field mb-3">
                <label>Date</label>
                <input type="date" className="input" value={dateVal} onChange={(e) => setDateVal(e.target.value)} />
              </div>
              <div className="field mb-3">
                <label>Time Slot (IST)</label>
                <div className="grid grid-4" style={{ gap: 6 }}>
                  {SLOTS.map((s) => (
                    <button
                      key={s}
                      type="button"
                      className="btn btn-sm"
                      style={{
                        padding: '6px 4px', fontSize: '0.76rem',
                        background: timeSlot === s ? '#0f172a' : '#fff',
                        color: timeSlot === s ? '#fff' : '#334155',
                        borderColor: '#cbd5e1',
                      }}
                      onClick={() => setTimeSlot(s)}
                    >
                      {s}
                    </button>
                  ))}
                </div>
              </div>
            </>
          ) : (
            <div style={{ background: '#ecfdf5', border: '1px solid #a7f3d0', borderRadius: 10, padding: 12, fontSize: '0.82rem', marginBottom: 14 }}>
              <strong>Per-minute billing:</strong> 5-minute hold ({formatINR(estimatedCost)}) is reserved now. Unused minutes are refunded automatically when you end the call.
            </div>
          )}

          <div className="field mb-3">
            <label>Topic / Goal for Mentor</label>
            <input className="input" value={topic} onChange={(e) => setTopic(e.target.value)} maxLength={240} />
          </div>

          <div style={{ fontSize: '0.78rem', color: '#059669', display: 'flex', alignItems: 'center', gap: 5, marginBottom: 12 }}>
            <CheckCircle2 size={14} /> Career Score &amp; skill gaps attach automatically (resume stays private).
          </div>

          <div className="flex justify-between items-center mb-3" style={{ fontSize: '0.9rem', fontWeight: 700 }}>
            <span>{bookingType === 'instant' ? 'Min. Hold (5 min)' : 'Slot Fee'}</span>
            <span className="mono" style={{ fontSize: '1.15rem', color: '#0f172a' }}>{formatINR(estimatedCost)}</span>
          </div>
          {user && (
            <div style={{ fontSize: '0.78rem', color: '#64748b', marginBottom: 12 }}>
              Wallet balance: <strong className="mono">{formatINR(wallet?.balance || 0)}</strong>
              {(wallet?.balance || 0) < estimatedCost && <> · <Link to="/wallet" style={{ color: '#2563eb', fontWeight: 600 }}>Recharge now</Link></>}
            </div>
          )}

          <button className={`btn btn-lg ${bookingType === 'instant' ? 'btn-emerald' : 'btn-primary'}`} style={{ width: '100%' }} onClick={handleBook} disabled={busy}>
            {busy ? 'Booking…' : bookingType === 'instant' ? `Connect Instantly · ${formatINR(c.rate_per_min)}/min` : `Confirm Slot · ${formatINR(estimatedCost)}`}
          </button>
        </div>
      </div>
    </div>
  );
}
