import React, { useEffect, useState, useRef } from 'react';
import { useParams, Link } from 'react-router-dom';
import { Send, Video, Phone, Mic, MicOff, VideoOff, PhoneOff, ArrowLeft, Star, CheckCircle2, Clock } from 'lucide-react';
import { api } from '../../lib/api';
import { useAuth } from '../../context/AuthContext';
import { Loader, StatusPill } from '../../components/common/UI';
import { formatINR } from '../../lib/format';

export default function LiveSessionRoom() {
  const { id } = useParams();
  const { user, refreshMe, toast } = useAuth();
  const [data, setData] = useState(null);
  const [msg, setMsg] = useState('');
  const [elapsedSec, setElapsedSec] = useState(0);
  const [micOn, setMicOn] = useState(true);
  const [camOn, setCamOn] = useState(true);
  const [notes, setNotes] = useState('');
  const [rating, setRating] = useState(5);
  const [comment, setComment] = useState('');
  const [busy, setBusy] = useState(false);
  const endRef = useRef(null);

  const load = () =>
    api(`/api/appointments/${id}`).then((d) => {
      setData(d);
      setNotes(d.appointment?.consultant_notes || '');
      if (d.review) { setRating(d.review.rating); setComment(d.review.comment || ''); }
    });

  useEffect(() => {
    load();
    const poll = setInterval(() => {
      api(`/api/appointments/${id}`).then((d) => setData((prev) => prev ? { ...prev, messages: d.messages, appointment: d.appointment } : d)).catch(() => {});
    }, 4000);
    return () => clearInterval(poll);
  }, [id]);

  useEffect(() => {
    if (data?.appointment?.status === 'completed') return;
    const iv = setInterval(() => setElapsedSec((s) => s + 1), 1000);
    return () => clearInterval(iv);
  }, [data?.appointment?.status]);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [data?.messages?.length]);

  if (!data) return <Loader text="Joining consultation room…" />;
  const { appointment: a, messages, review } = data;
  const brief = a.career_brief || {};
  const isParticipant = user?.id === a.student_id || user?.id === a.consultant_user_id;
  const mins = Math.floor(elapsedSec / 60);
  const secs = String(elapsedSec % 60).padStart(2, '0');
  const billedMins = Math.max(1, Math.ceil(elapsedSec / 60));

  const sendMsg = async () => {
    if (!msg.trim()) return;
    const text = msg;
    setMsg('');
    try {
      const res = await api(`/api/appointments/${id}/messages`, { method: 'POST', body: { message: text } });
      setData((prev) => ({ ...prev, messages: [...prev.messages, res.message] }));
    } catch (err) {
      toast(err.message, 'error');
    }
  };

  const endSession = async () => {
    setBusy(true);
    try {
      const res = await api(`/api/appointments/${id}/complete`, {
        method: 'POST',
        body: { consultant_notes: notes, billed_minutes: a.booking_type === 'instant' ? billedMins : a.duration_min },
      });
      await load();
      await refreshMe();
      toast(`Session completed! Final charge: ${formatINR(res.final_amount)}`, 'success');
    } catch (err) {
      toast(err.message, 'error');
    } finally {
      setBusy(false);
    }
  };

  const submitReview = async () => {
    try {
      await api(`/api/appointments/${id}/review`, { method: 'POST', body: { rating, comment } });
      toast('Thanks for rating your mentor!', 'success');
      load();
    } catch (err) {
      toast(err.message, 'error');
    }
  };

  return (
    <div>
      <div className="page-header">
        <div className="flex items-center gap-3">
          <Link to="/appointments" className="btn btn-secondary btn-icon btn-sm"><ArrowLeft size={16} /></Link>
          <div>
            <div className="flex items-center gap-2 flex-wrap">
              <h2 style={{ fontSize: '1.25rem' }}>{a.topic}</h2>
              <StatusPill status={a.status} />
            </div>
            <div style={{ fontSize: '0.8rem', color: '#64748b' }}>
              Room <code className="mono">{a.room_code}</code> · {a.mode.toUpperCase()} · {a.booking_type}
            </div>
          </div>
        </div>
        <div className="flex items-center gap-2">
          <span className="badge badge-dark mono" style={{ padding: '7px 12px' }}>
            <Clock size={13} /> {mins}:{secs}
          </span>
          {a.booking_type === 'instant' && a.status !== 'completed' && (
            <span className="badge badge-emerald mono" style={{ padding: '7px 12px' }}>
              Live meter: {formatINR(billedMins * (a.rate_per_min || 0))}
            </span>
          )}
        </div>
      </div>

      <div className="grid grid-main-side">
        {/* Main Room: Call Stage + Live Chat */}
        <div className="flex-col gap-3">
          {(a.mode === 'video' || a.mode === 'audio') && (
            <div className="card card-dark" style={{ padding: 24, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 16 }}>
              <div className="flex items-center gap-4">
                <img src={a.consultant_avatar || '/assets/priya.jpg'} alt={a.consultant_name} className="consultant-avatar-lg" style={{ border: '3px solid #2563eb' }} />
                <div>
                  <h3 style={{ color: '#fff' }}>{a.consultant_name}</h3>
                  <p style={{ fontSize: '0.82rem' }}>{a.consultant_title}</p>
                  <span className="badge badge-emerald mt-2">{a.status === 'completed' ? 'Call Ended' : 'Call room ready'}</span>
                </div>
              </div>
              {a.status !== 'completed' && isParticipant && (
                <a className="btn btn-sm" style={{ background: '#2563eb', color: '#fff' }} href={`https://meet.jit.si/MrCareer-${a.id}${a.mode === 'audio' ? '#config.startWithVideoMuted=true' : ''}`} target="_blank" rel="noreferrer">
                  Join {a.mode} call
                </a>
              )}
            </div>
          )}

          {/* Chat Thread */}
          <div className="card" style={{ display: 'flex', flexDirection: 'column', height: 390 }}>
            <div style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: 10 }}>
              {messages.map((m) => {
                const mine = m.sender_id === user?.id;
                return (
                  <div key={m.id} className={`chat-bubble ${mine ? 'chat-bubble-user' : 'chat-bubble-other'}`}>
                    <div style={{ fontSize: '0.68rem', opacity: 0.78, marginBottom: 2, textTransform: 'capitalize' }}>
                      {mine ? 'You' : m.sender_role}
                    </div>
                    {m.message}
                  </div>
                );
              })}
              <div ref={endRef} />
            </div>
            {isParticipant && a.status !== 'completed' && (
              <div className="flex gap-2 mt-3" style={{ paddingTop: 10, borderTop: '1px solid #eef2f7' }}>
                <input
                  className="input"
                  value={msg}
                  onChange={(e) => setMsg(e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && sendMsg()}
                  placeholder="Type a message…"
                />
                <button className="btn btn-primary" onClick={sendMsg}><Send size={15} /></button>
              </div>
            )}
          </div>
        </div>

        {/* Right Panel: Career Brief + Action Notes + Rating */}
        <div className="flex-col gap-4">
          <div className="card">
            <h3 className="mb-2">Auto-Attached Career Brief</h3>
            <p style={{ fontSize: '0.78rem', marginBottom: 10 }}>Privacy-safe summary — resumes &amp; interview transcripts remain private.</p>
            <div style={{ fontSize: '0.86rem', display: 'flex', flexDirection: 'column', gap: 6 }}>
              <div><strong>Student:</strong> {brief.student_name || a.student_name}</div>
              <div><strong>Target Role:</strong> {brief.target_role || '—'}</div>
              <div><strong>Skill Score:</strong> <span className="mono badge badge-primary">{brief.skill_score ?? '—'} / 900</span></div>
              {brief.top_gaps?.length > 0 && (
                <div>
                  <strong style={{ display: 'block', marginBottom: 4 }}>Top Gaps:</strong>
                  <div className="flex flex-wrap gap-1">{brief.top_gaps.map((g) => <span key={g} className="badge badge-crimson">{g}</span>)}</div>
                </div>
              )}
            </div>
          </div>

          <div className="card flex-col gap-2">
            <h3>Mentor Action Notes</h3>
            <textarea
              className="textarea"
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              disabled={user?.role === 'student' || a.status === 'completed'}
              placeholder="Action items, project suggestions, next quiz/coding targets…"
            />
            {a.status !== 'completed' && isParticipant && (
              <button className="btn btn-emerald" onClick={endSession} disabled={busy}>
                <CheckCircle2 size={15} /> Complete &amp; Settle Session
              </button>
            )}
          </div>

          {a.status === 'completed' && user?.role === 'student' && (
            <div className="card flex-col gap-2">
              <h3>{review ? 'Your Rating' : 'Rate This Mentor'}</h3>
              <div className="flex gap-1">
                {[1, 2, 3, 4, 5].map((n) => (
                  <button key={n} type="button" onClick={() => setRating(n)} className="btn btn-ghost btn-sm" style={{ padding: 4 }}>
                    <Star size={20} fill={n <= rating ? '#d97706' : 'none'} color="#d97706" />
                  </button>
                ))}
              </div>
              <textarea className="textarea" style={{ minHeight: 70 }} value={comment} onChange={(e) => setComment(e.target.value)} placeholder="Share how this mentoring session helped…" />
              <button className="btn btn-primary btn-sm" onClick={submitReview}>{review ? 'Update Review' : 'Submit Review'}</button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
