import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Video, Phone, MessageSquare, ArrowRight, CalendarCheck } from 'lucide-react';
import { api } from '../../lib/api';
import { useAuth } from '../../context/AuthContext';
import { Loader, EmptyState, StatusPill } from '../../components/common/UI';
import { formatDateTime, formatINR } from '../../lib/format';

export default function AppointmentsPage() {
  const { user } = useAuth();
  const [apts, setApts] = useState(null);

  useEffect(() => {
    api('/api/appointments').then((d) => setApts(d.appointments || []));
  }, []);

  if (!apts) return <Loader />;

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>{user?.role === 'admin' ? 'All Agency Bookings' : 'My Consultation Sessions'}</h1>
          <p style={{ marginTop: 4 }}>Open live rooms, view mentor action notes, or leave ratings.</p>
        </div>
        {user?.role === 'student' && <Link to="/consultants" className="btn btn-primary">Book New Session</Link>}
      </div>

      {apts.length === 0 ? (
        <EmptyState
          icon={CalendarCheck}
          title="No sessions booked yet"
          description="Connect with a verified career consultant for instant chat or schedule a 1:1 video session."
          action={user?.role === 'student' ? <Link to="/consultants" className="btn btn-primary">Browse Consultants</Link> : null}
        />
      ) : (
        <div className="flex-col gap-3">
          {apts.map((a) => (
            <div key={a.id} className="card card-tight flex justify-between items-center flex-wrap gap-3">
              <div className="flex items-center gap-3">
                <img src={a.consultant_avatar || '/assets/priya.jpg'} alt={a.consultant_name} className="consultant-avatar" style={{ width: 52, height: 52 }} />
                <div>
                  <div className="flex items-center gap-2 flex-wrap">
                    <strong>{user?.role === 'consultant' ? a.student_name : a.consultant_name}</strong>
                    <StatusPill status={a.status} />
                    <span className="badge badge-neutral" style={{ textTransform: 'capitalize' }}>
                      {a.mode === 'video' ? <Video size={11} /> : a.mode === 'audio' ? <Phone size={11} /> : <MessageSquare size={11} />} {a.mode} · {a.booking_type}
                    </span>
                  </div>
                  <div style={{ fontSize: '0.84rem', color: '#334155', marginTop: 2 }}>{a.topic}</div>
                  <div style={{ fontSize: '0.76rem', color: '#64748b', marginTop: 2 }}>
                    {formatDateTime(a.scheduled_at || a.created_at)} · <span className="mono">{formatINR(a.amount)}</span>
                    {a.room_code && <> · Room: <code className="mono">{a.room_code}</code></>}
                  </div>
                </div>
              </div>
              <Link to={`/session/${a.id}`} className={`btn btn-sm ${a.status === 'live' ? 'btn-emerald' : 'btn-secondary'}`}>
                {a.status === 'live' ? 'Join Live Room' : 'Open Session'} <ArrowRight size={13} />
              </Link>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
