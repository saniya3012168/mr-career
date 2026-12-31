import React, { useState, useEffect } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import { GraduationCap, Briefcase, ShieldCheck, ArrowLeft, KeyRound } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

const ROLES = [
  {
    key: 'student',
    label: 'Student / User',
    icon: GraduationCap,
    desc: 'Build your 900-pt Skill Score, verify skills, practice mock interviews & book consultants.',
    demo: { email: 'aarav@student.in', pass: 'Student@123' },
    canSignup: true,
    redirect: '/dashboard',
  },
  {
    key: 'consultant',
    label: 'Consultant',
    icon: Briefcase,
    desc: 'Manage live online status, availability slots, 1:1 sessions & mentor earnings.',
    demo: { email: 'priya@mrcareer.in', pass: 'Consult@123' },
    canSignup: true,
    redirect: '/consultant',
  },
  {
    key: 'admin',
    label: 'Admin Owner',
    icon: ShieldCheck,
    desc: 'Manage agency consultants, rates, bookings, batches & privacy-safe analytics.',
    demo: { email: 'admin@mrcareer.in', pass: 'Admin@123' },
    canSignup: false,
    redirect: '/admin',
  },
];

export default function AuthPage() {
  const [params] = useSearchParams();
  const initialRole = ['student', 'consultant', 'admin'].includes(params.get('role')) ? params.get('role') : 'student';
  const [role, setRole] = useState(initialRole);
  const [mode, setMode] = useState(params.get('mode') === 'register' && initialRole !== 'admin' ? 'register' : 'login');
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  const { login, register, user } = useAuth();
  const navigate = useNavigate();

  const meta = ROLES.find((r) => r.key === role) || ROLES[0];

  useEffect(() => {
    if (user) {
      navigate(user.role === 'admin' ? '/admin' : user.role === 'consultant' ? '/consultant' : '/dashboard', { replace: true });
    }
  }, [user, navigate]);

  const handleRoleSwitch = (nextRole) => {
    setRole(nextRole);
    setError('');
    if (nextRole === 'admin') setMode('login');
  };

  const fillDemo = () => {
    setEmail(meta.demo.email);
    setPassword(meta.demo.pass);
    setMode('login');
    setError('');
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setBusy(true);
    try {
      const u = mode === 'register'
        ? await register(name, email, password, role)
        : await login(email, password, role);
      navigate(u.role === 'admin' ? '/admin' : u.role === 'consultant' ? '/consultant' : '/dashboard');
    } catch (err) {
      setError(err.message || 'Authentication failed.');
    } finally {
      setBusy(false);
    }
  };

  return (
    <div style={{ minHeight: '100vh', display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(340px, 1fr))', background: '#f6f7fb' }}>
      {/* Left Brand Panel */}
      <div style={{ background: '#0f172a', color: '#fff', padding: '44px 48px', display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
        <div>
          <Link to="/" className="flex items-center gap-2" style={{ color: '#cbd5e1', fontSize: '0.88rem', marginBottom: 40 }}>
            <ArrowLeft size={16} /> Back to Home
          </Link>
          <div className="flex items-center gap-3 mb-4">
            <div className="brand-mark" style={{ width: 42, height: 42, fontSize: '1.1rem' }}>M</div>
            <span style={{ fontFamily: 'var(--font-display)', fontWeight: 800, fontSize: '1.3rem' }}>Mr.Career 2.0</span>
          </div>
          <h1 style={{ color: '#fff', fontSize: '2.1rem', marginTop: 18 }}>
            {role === 'admin' ? 'Agency Owner Control Center' : role === 'consultant' ? 'Consultant Mentor Workspace' : 'Your AI Career & Mentor Hub'}
          </h1>
          <p style={{ color: '#94a3b8', marginTop: 14, maxWidth: 420, fontSize: '0.96rem', lineHeight: 1.65 }}>
            {meta.desc}
          </p>
        </div>

        <div style={{ background: 'rgba(255,255,255,0.06)', border: '1px solid rgba(255,255,255,0.1)', borderRadius: 16, padding: 18, marginTop: 36 }}>
          <div style={{ fontSize: '0.72rem', textTransform: 'uppercase', letterSpacing: '0.07em', color: '#60a5fa', fontWeight: 700, display: 'flex', alignItems: 'center', gap: 6 }}>
            <KeyRound size={13} /> Quick Demo Access ({meta.label})
          </div>
          <div className="mono" style={{ fontSize: '0.82rem', color: '#e2e8f0', marginTop: 8 }}>
            {meta.demo.email} &nbsp; / &nbsp; {meta.demo.pass}
          </div>
          <button type="button" className="btn btn-sm mt-3" style={{ background: '#2563eb', color: '#fff' }} onClick={fillDemo}>
            Autofill {meta.label} Credentials
          </button>
        </div>
      </div>

      {/* Right Form Panel */}
      <div style={{ display: 'grid', placeItems: 'center', padding: '40px 24px' }}>
        <div className="card" style={{ width: '100%', maxWidth: 460, padding: 30, boxShadow: 'var(--shadow-md)' }}>
          {/* 3-Role Selector */}
          <div className="tabs" style={{ width: '100%', display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', marginBottom: 22 }}>
            {ROLES.map(({ key, label, icon: Icon }) => (
              <button
                key={key}
                type="button"
                className={`tab-btn ${role === key ? 'active' : ''}`}
                style={{ justifyContent: 'center', padding: '9px 6px', fontSize: '0.78rem' }}
                onClick={() => handleRoleSwitch(key)}
              >
                <Icon size={14} /> {label.split(' ')[0]}
              </button>
            ))}
          </div>

          <h2>{mode === 'login' ? `${meta.label} Sign In` : `Create ${meta.label} Account`}</h2>
          <p style={{ fontSize: '0.86rem', marginTop: 4, marginBottom: 20 }}>
            {role === 'admin'
              ? 'Admin access is restricted to the agency owner.'
              : 'Enter your credentials to continue.'}
          </p>

          {error && (
            <div style={{ background: 'var(--crimson-soft)', color: 'var(--crimson)', padding: '10px 12px', borderRadius: 9, fontSize: '0.84rem', fontWeight: 500, marginBottom: 14 }}>
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="flex-col gap-3">
            {mode === 'register' && (
              <div className="field">
                <label htmlFor="auth-name">Full Name</label>
                <input id="auth-name" className="input" value={name} onChange={(e) => setName(e.target.value)} placeholder="e.g., Riya Verma" required />
              </div>
            )}
            <div className="field">
              <label htmlFor="auth-email">Email Address</label>
              <input id="auth-email" type="email" className="input" value={email} onChange={(e) => setEmail(e.target.value)} placeholder={meta.demo.email} required />
            </div>
            <div className="field">
              <label htmlFor="auth-password">Password</label>
              <input id="auth-password" type="password" className="input" value={password} onChange={(e) => setPassword(e.target.value)} placeholder="••••••••" required minLength={6} />
            </div>
            <button type="submit" className="btn btn-primary btn-lg mt-2" disabled={busy}>
              {busy ? 'Please wait…' : mode === 'login' ? `Sign In as ${meta.label}` : 'Create Account'}
            </button>
          </form>

          {meta.canSignup && (
            <div style={{ textAlign: 'center', marginTop: 18, fontSize: '0.86rem', color: '#64748b' }}>
              {mode === 'login' ? (
                <>New here? <button type="button" className="btn btn-ghost btn-sm" style={{ color: '#2563eb' }} onClick={() => { setMode('register'); setError(''); }}>Create an account</button></>
              ) : (
                <>Already registered? <button type="button" className="btn btn-ghost btn-sm" style={{ color: '#2563eb' }} onClick={() => { setMode('login'); setError(''); }}>Sign in</button></>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
