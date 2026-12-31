import React, { createContext, useContext, useEffect, useState, useCallback } from 'react';
import { api, getToken, setToken } from '../lib/api';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [wallet, setWallet] = useState({ balance: 0, currency: 'INR' });
  const [streak, setStreak] = useState({ current_streak: 0, best_streak: 0 });
  const [unreadCount, setUnreadCount] = useState(0);
  const [consultantInfo, setConsultantInfo] = useState(null);
  const [loading, setLoading] = useState(true);
  const [toasts, setToasts] = useState([]);

  const toast = useCallback((message, type = 'info') => {
    const id = Date.now() + Math.random();
    setToasts((prev) => [...prev, { id, message, type }]);
    setTimeout(() => setToasts((prev) => prev.filter((t) => t.id !== id)), 3600);
  }, []);

  const refreshMe = useCallback(async () => {
    if (!getToken()) {
      setUser(null);
      setLoading(false);
      return null;
    }
    try {
      const data = await api('/api/auth/me');
      setUser(data.user);
      setWallet(data.wallet || { balance: 0, currency: 'INR' });
      setStreak(data.streak || { current_streak: 0, best_streak: 0 });
      setUnreadCount(data.unread_notifications || 0);
      setConsultantInfo(data.consultant || null);
      return data.user;
    } catch {
      setToken('');
      setUser(null);
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refreshMe();
  }, [refreshMe]);

  const login = async (email, password, role) => {
    const data = await api('/api/auth/login', { method: 'POST', body: { email, password, role } });
    setToken(data.token);
    await refreshMe();
    toast(`Welcome back, ${data.user.name}!`, 'success');
    return data.user;
  };

  const register = async (name, email, password, role = 'student') => {
    const data = await api('/api/auth/register', { method: 'POST', body: { name, email, password, role } });
    setToken(data.token);
    await refreshMe();
    toast(`Account created! Welcome to Mr.Career, ${data.user.name}.`, 'success');
    return data.user;
  };

  const logout = () => {
    setToken('');
    setUser(null);
    setConsultantInfo(null);
    toast('Signed out successfully.', 'info');
  };

  return (
    <AuthContext.Provider value={{ user, wallet, streak, unreadCount, consultantInfo, loading, login, register, logout, refreshMe, toast, setWallet }}>
      {children}
      <div className="toast-container" aria-live="polite">
        {toasts.map((t) => (
          <div key={t.id} className="toast" style={{ borderLeft: `4px solid ${t.type === 'error' ? '#dc2626' : t.type === 'success' ? '#059669' : '#2563eb'}` }}>
            {t.message}
          </div>
        ))}
      </div>
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
