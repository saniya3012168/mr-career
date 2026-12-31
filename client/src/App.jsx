import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import { ErrorBoundary, Loader } from './components/common/UI';
import AppLayout from './components/common/AppLayout';

import Landing from './pages/Landing';
import AuthPage from './pages/AuthPage';
import Dashboard from './pages/student/Dashboard';
import ResumeAndSkills from './pages/student/ResumeAndSkills';
import { CareerRoles, SkillGap } from './pages/student/CareersAndGap';
import { JobsPage, LearningPage } from './pages/student/JobsAndLearning';
import ProfilePage from './pages/student/ProfilePage';
import CoachPage from './pages/student/CoachPage';
import InterviewRoom from './pages/student/InterviewRoom';
import QuizzesPage from './pages/student/QuizzesPage';
import CodingArena from './pages/student/CodingArena';
import { HeatmapPage, SimulatorAndPulse, DailyAndBadges, SimulationPage } from './pages/student/AdvancedLab';

import ConsultantsDirectory from './pages/shared/ConsultantsDirectory';
import ConsultantProfile from './pages/shared/ConsultantProfile';
import WalletPage from './pages/shared/WalletPage';
import AppointmentsPage from './pages/shared/AppointmentsPage';
import LiveSessionRoom from './pages/shared/LiveSessionRoom';

import ConsultantDashboard from './pages/consultant/ConsultantDashboard';
import AdminDashboard from './pages/admin/AdminDashboard';
import AtsCheck from './pages/student/AtsCheck';

function ProtectedRoute({ allowedRoles, children }) {
  const { user, loading } = useAuth();
  if (loading) return <Loader text="Verifying session…" />;
  if (!user) return <Navigate to="/login" replace />;
  if (allowedRoles && !allowedRoles.includes(user.role)) {
    return <Navigate to={user.role === 'admin' ? '/admin' : user.role === 'consultant' ? '/consultant' : '/dashboard'} replace />;
  }
  return children;
}

export default function App() {
  return (
    <ErrorBoundary>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            {/* Public routes */}
            <Route path="/" element={<Landing />} />
            <Route path="/login" element={<AuthPage />} />
            <Route path="/register" element={<AuthPage />} />

            {/* Authenticated workspace wrapped in sidebar layout */}
            <Route element={<ProtectedRoute><AppLayout /></ProtectedRoute>}>
              {/* Student */}
              <Route path="/dashboard" element={<ProtectedRoute allowedRoles={['student']}><Dashboard /></ProtectedRoute>} />
              <Route path="/resume" element={<ProtectedRoute allowedRoles={['student']}><ResumeAndSkills /></ProtectedRoute>} />
              <Route path="/ats" element={<ProtectedRoute allowedRoles={['student']}><AtsCheck /></ProtectedRoute>} />
              <Route path="/careers" element={<ProtectedRoute allowedRoles={['student']}><CareerRoles /></ProtectedRoute>} />
              <Route path="/skill-gap" element={<ProtectedRoute allowedRoles={['student']}><SkillGap /></ProtectedRoute>} />
              <Route path="/jobs" element={<ProtectedRoute allowedRoles={['student']}><JobsPage /></ProtectedRoute>} />
              <Route path="/learning" element={<ProtectedRoute allowedRoles={['student']}><LearningPage /></ProtectedRoute>} />
              <Route path="/coach" element={<ProtectedRoute allowedRoles={['student']}><CoachPage /></ProtectedRoute>} />
              <Route path="/interview" element={<ProtectedRoute allowedRoles={['student']}><InterviewRoom /></ProtectedRoute>} />
              <Route path="/quizzes" element={<ProtectedRoute allowedRoles={['student']}><QuizzesPage /></ProtectedRoute>} />
              <Route path="/coding" element={<ProtectedRoute allowedRoles={['student']}><CodingArena /></ProtectedRoute>} />
              <Route path="/heatmap" element={<ProtectedRoute allowedRoles={['student']}><HeatmapPage /></ProtectedRoute>} />
              <Route path="/simulator" element={<ProtectedRoute allowedRoles={['student']}><SimulatorAndPulse /></ProtectedRoute>} />
              <Route path="/daily" element={<ProtectedRoute allowedRoles={['student']}><DailyAndBadges /></ProtectedRoute>} />
              <Route path="/simulation" element={<ProtectedRoute allowedRoles={['student']}><SimulationPage /></ProtectedRoute>} />

              {/* Shared Authenticated */}
              <Route path="/profile" element={<ProfilePage />} />
              <Route path="/wallet" element={<WalletPage />} />
              <Route path="/appointments" element={<AppointmentsPage />} />
              <Route path="/session/:id" element={<LiveSessionRoom />} />

              {/* Consultant Employee Portal */}
              <Route path="/consultant" element={<ProtectedRoute allowedRoles={['consultant']}><ConsultantDashboard /></ProtectedRoute>} />

              {/* Admin Agency Owner Console */}
              <Route path="/admin" element={<ProtectedRoute allowedRoles={['admin']}><AdminDashboard /></ProtectedRoute>} />
            </Route>

            {/* Public or Logged-In Consultant Directory */}
            <Route path="/consultants" element={<MaybeWrapped><ConsultantsDirectory /></MaybeWrapped>} />
            <Route path="/consultants/:id" element={<MaybeWrapped><ConsultantProfile /></MaybeWrapped>} />

            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </ErrorBoundary>
  );
}

function MaybeWrapped({ children }) {
  const { user, loading } = useAuth();
  if (loading) return <Loader />;
  if (!user) return children;
  return (
    <div style={{ minHeight: '100vh', background: 'var(--bg)' }}>
      <Routes>
        <Route element={<AppLayout />}>
          <Route path="*" element={children} />
        </Route>
      </Routes>
    </div>
  );
}
