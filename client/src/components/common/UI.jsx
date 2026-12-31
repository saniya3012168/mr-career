import React from 'react';
import { Lock } from 'lucide-react';
import { scoreColor } from '../../lib/format';

export function ScoreGauge({ score = 0, max = 900, size = 180, breakdown = null }) {
  const pct = Math.min(1, Math.max(0, Number(score) / max));
  const stroke = 13;
  const r = (size - stroke) / 2;
  const circ = 2 * Math.PI * r;
  const dash = circ * (1 - pct);
  const color = scoreColor(score);

  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 16 }}>
      <div style={{ position: 'relative', width: size, height: size }}>
        <svg width={size} height={size} style={{ transform: 'rotate(-90deg)' }}>
          <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="#e2e8f0" strokeWidth={stroke} />
          <circle
            cx={size / 2}
            cy={size / 2}
            r={r}
            fill="none"
            stroke={color}
            strokeWidth={stroke}
            strokeLinecap="round"
            strokeDasharray={circ}
            strokeDashoffset={dash}
            style={{ transition: 'stroke-dashoffset 0.7s ease, stroke 0.3s ease' }}
          />
        </svg>
        <div
          style={{
            position: 'absolute',
            inset: 0,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
          }}
        >
          <span className="mono" style={{ fontSize: size * 0.22, fontWeight: 800, color: '#0f172a', lineHeight: 1 }}>
            {Math.round(score)}
          </span>
          <span style={{ fontSize: '0.78rem', fontWeight: 600, color: '#64748b', marginTop: 4 }}>/ {max} pts</span>
        </div>
      </div>

      {breakdown && (
        <div style={{ width: '100%', display: 'flex', flexDirection: 'column', gap: 10 }}>
          {Object.entries(breakdown).map(([key, item]) => {
            const fillPct = item.max ? Math.min(100, (Number(item.score) / item.max) * 100) : 0;
            const locked = Boolean(item.locked);
            return (
              <div key={key}>
                <div className="flex justify-between items-center" style={{ fontSize: '0.8rem', marginBottom: 4 }}>
                  <span style={{ fontWeight: 600, color: locked ? '#94a3b8' : '#334155', display: 'inline-flex', alignItems: 'center', gap: 5 }}>
                    {locked && <Lock size={12} />}
                    {item.label}
                  </span>
                  <span className="mono" style={{ fontWeight: 600, color: locked ? '#94a3b8' : '#0f172a' }}>
                    {locked ? 'Locked' : `${Math.round(item.score)}/${item.max}`}
                  </span>
                </div>
                <div className="progress-track">
                  <div
                    className="progress-fill"
                    style={{
                      width: `${locked ? 0 : fillPct}%`,
                      background: locked ? '#cbd5e1' : key === 'verified_skills' ? '#059669' : key === 'interview' ? '#0d9488' : '#2563eb',
                    }}
                  />
                </div>
                <div style={{ fontSize: '0.72rem', color: '#64748b', marginTop: 2 }}>{item.note}</div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}

export function Loader({ text = 'Loading…' }) {
  return (
    <div style={{ padding: 40, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 12 }}>
      <div
        style={{
          width: 30,
          height: 30,
          border: '3px solid #e2e8f0',
          borderTopColor: '#2563eb',
          borderRadius: '50%',
          animation: 'spin 0.7s linear infinite',
        }}
      />
      <span style={{ fontSize: '0.88rem', color: '#64748b', fontWeight: 500 }}>{text}</span>
      <style>{`@keyframes spin { to { transform: rotate(360deg); } }`}</style>
    </div>
  );
}

export function EmptyState({ icon: Icon, title, description, action }) {
  return (
    <div className="card" style={{ textAlign: 'center', padding: '44px 24px', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 10 }}>
      {Icon && (
        <div style={{ width: 48, height: 48, borderRadius: 14, background: '#eff6ff', color: '#2563eb', display: 'grid', placeItems: 'center', marginBottom: 4 }}>
          <Icon size={24} />
        </div>
      )}
      <h3>{title}</h3>
      <p style={{ maxWidth: 420, fontSize: '0.9rem' }}>{description}</p>
      {action && <div className="mt-2">{action}</div>}
    </div>
  );
}

export function Modal({ open, onClose, title, children }) {
  if (!open) return null;
  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-panel" onClick={(e) => e.stopPropagation()}>
        <div className="flex justify-between items-center mb-4">
          <h3>{title}</h3>
          <button className="btn btn-ghost btn-sm" onClick={onClose} aria-label="Close">✕</button>
        </div>
        {children}
      </div>
    </div>
  );
}

export function StatusPill({ status }) {
  const s = (status || '').toLowerCase();
  if (s === 'online') return <span className="badge badge-emerald"><span className="status-dot status-online" /> Online</span>;
  if (s === 'busy') return <span className="badge badge-amber"><span className="status-dot status-busy" /> Busy</span>;
  if (s === 'live') return <span className="badge badge-emerald"><span className="status-dot status-online" /> Live Now</span>;
  if (s === 'confirmed') return <span className="badge badge-primary">Confirmed</span>;
  if (s === 'completed' || s === 'passed') return <span className="badge badge-emerald">Completed</span>;
  if (s === 'cancelled' || s === 'failed') return <span className="badge badge-crimson" style={{ textTransform: 'capitalize' }}>{status}</span>;
  return <span className="badge badge-neutral" style={{ textTransform: 'capitalize' }}><span className="status-dot status-offline" /> {status || 'Offline'}</span>;
}

export class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, message: '' };
  }
  static getDerivedStateFromError(error) {
    return { hasError: true, message: error?.message || 'Unexpected rendering error.' };
  }
  render() {
    if (this.state.hasError) {
      return (
        <div style={{ padding: 48, textAlign: 'center' }}>
          <h2>Something went wrong</h2>
          <p className="mt-2">{this.state.message}</p>
          <button className="btn btn-primary mt-4" onClick={() => window.location.reload()}>Reload Page</button>
        </div>
      );
    }
    return this.props.children;
  }
}
