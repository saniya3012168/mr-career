import React, { useState } from 'react';
import { NavLink, useNavigate, Outlet } from 'react-router-dom';
import {
  LayoutDashboard, FileUp, Sparkles, Compass, Target, Briefcase, BookOpen,
  MessageSquare, Mic, ClipboardCheck, Code2, Flame, TrendingUp, Layers,
  Users, CalendarCheck, Wallet, LogOut, Menu, X, ShieldCheck, User,
  FileSearch, Gamepad2,
} from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { formatINR } from '../../lib/format';

const STUDENT_NAV = [
  {
    label: 'Core Intelligence',
    items: [
      { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
      { to: '/resume', label: 'Resume & Skills', icon: FileUp },
      { to: '/ats', label: 'ATS Check', icon: FileUp },
      { to: '/careers', label: 'Career Roles', icon: Compass },
      { to: '/skill-gap', label: 'Skill Gap', icon: Target },
      { to: '/jobs', label: 'Job Matches', icon: Briefcase },
      { to: '/learning', label: 'Learning Path', icon: BookOpen },
    ],
  },
  {
    label: 'AI & Verification',
    items: [
      { to: '/coach', label: 'AI Career Coach', icon: MessageSquare },
      { to: '/interview', label: 'Interview Room', icon: Mic },
      { to: '/quizzes', label: 'Skill Quizzes', icon: ClipboardCheck },
      { to: '/coding', label: 'Coding Arena', icon: Code2 },
    ],
  },
  {
    label: 'Live Consultants',
    items: [
      { to: '/consultants', label: 'Book Consultant', icon: Users },
      { to: '/appointments', label: 'My Sessions', icon: CalendarCheck },
      { to: '/wallet', label: 'Wallet & Credits', icon: Wallet },
    ],
  },
  {
    label: 'Advanced Lab',
    items: [
      { to: '/heatmap', label: 'JD Heatmap', icon: FileSearch },
      { to: '/simulator', label: 'Future & Pulse', icon: TrendingUp },
      { to: '/daily', label: 'Daily & Badges', icon: Flame },
      { to: '/simulation', label: 'Role Simulation', icon: Gamepad2 },
      { to: '/profile', label: 'Profile & Batch', icon: User },
    ],
  },
];

const CONSULTANT_NAV = [
  {
    label: 'Consultant Portal',
    items: [
      { to: '/consultant', label: 'My Dashboard', icon: LayoutDashboard },
      { to: '/appointments', label: 'Client Sessions', icon: CalendarCheck },
      { to: '/profile', label: 'My Profile', icon: User },
    ],
  },
];

const ADMIN_NAV = [
  {
    label: 'Agency Owner',
    items: [
      { to: '/admin', label: 'Agency Console', icon: ShieldCheck },
      { to: '/consultants', label: 'Public Directory', icon: Users },
      { to: '/appointments', label: 'All Bookings', icon: CalendarCheck },
      { to: '/profile', label: 'Admin Profile', icon: User },
    ],
  },
];

export default function AppLayout() {
  const { user, wallet, streak, logout } = useAuth();
  const [open, setOpen] = useState(false);
  const navigate = useNavigate();

  const sections =
    user?.role === 'admin' ? ADMIN_NAV :
    user?.role === 'consultant' ? CONSULTANT_NAV :
    STUDENT_NAV;

  const handleLogout = () => {
    logout();
    navigate('/');
  };

  return (
    <div className="app-shell">
      <div className={`sidebar-overlay ${open ? 'open' : ''}`} onClick={() => setOpen(false)} />
      <aside className={`sidebar ${open ? 'open' : ''}`}>
        <div className="sidebar-brand">
          <div className="brand-mark">M</div>
          <div>
            <div style={{ lineHeight: 1.1 }}>Mr.Career <span style={{ color: '#60a5fa' }}>2.0</span></div>
            <div style={{ fontSize: '0.67rem', color: '#94a3b8', fontWeight: 500, letterSpacing: '0.02em' }}>
              {user?.role === 'admin' ? 'Agency Owner Portal' : user?.role === 'consultant' ? 'Consultant Workspace' : 'Career Intelligence'}
            </div>
          </div>
          <button
            className="btn btn-ghost btn-icon mobile-menu-btn"
            style={{ marginLeft: 'auto', color: '#fff' }}
            onClick={() => setOpen(false)}
          >
            <X size={18} />
          </button>
        </div>

        {sections.map((sec) => (
          <div key={sec.label} className="nav-section">
            <div className="nav-label">{sec.label}</div>
            {sec.items.map(({ to, label, icon: Icon }) => (
              <NavLink
                key={to}
                to={to}
                onClick={() => setOpen(false)}
                className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}
              >
                <Icon size={17} />
                <span>{label}</span>
              </NavLink>
            ))}
          </div>
        ))}

        <div className="sidebar-footer">
          <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 10 }}>
            <div style={{ width: 34, height: 34, borderRadius: 10, background: '#1e293b', display: 'grid', placeItems: 'center', color: '#60a5fa', fontWeight: 700, fontSize: '0.88rem' }}>
              {(user?.name || 'U')[0].toUpperCase()}
            </div>
            <div style={{ minWidth: 0 }}>
              <div style={{ color: '#fff', fontWeight: 600, fontSize: '0.84rem', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                {user?.name}
              </div>
              <div style={{ fontSize: '0.72rem', color: '#94a3b8', textTransform: 'capitalize' }}>
                {user?.role} account
              </div>
            </div>
          </div>
          <button className="btn btn-sm" style={{ width: '100%', background: 'rgba(255,255,255,0.08)', color: '#e2e8f0' }} onClick={handleLogout}>
            <LogOut size={14} /> Sign Out
          </button>
        </div>
      </aside>

      <div className="main-area">
        <header className="topbar">
          <div className="flex items-center gap-3">
            <button className="btn btn-secondary btn-icon mobile-menu-btn" onClick={() => setOpen(true)} aria-label="Open menu">
              <Menu size={18} />
            </button>
            <span className="badge badge-neutral" style={{ textTransform: 'capitalize' }}>
              <Sparkles size={12} color="#2563eb" /> {user?.role} Mode
            </span>
          </div>

          <div className="flex items-center gap-2">
            {user?.role === 'student' && (
              <>
                <NavLink to="/daily" className="badge badge-amber" style={{ padding: '6px 11px', fontSize: '0.78rem' }} title="Daily Streak">
                  <Flame size={14} /> {streak?.current_streak || 0} day streak
                </NavLink>
                <NavLink to="/wallet" className="badge badge-emerald mono" style={{ padding: '6px 11px', fontSize: '0.8rem' }} title="Wallet Balance">
                  <Wallet size={13} /> {formatINR(wallet?.balance || 0)}
                </NavLink>
              </>
            )}
          </div>
        </header>

        <main className="page-body">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
