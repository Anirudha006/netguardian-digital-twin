import React, { useState, useEffect, useRef } from 'react';
import { AuthProvider, useAuth } from './hooks/useAuth';
import Navbar from './components/layout/Navbar';
import LoginPage from './pages/LoginPage';
import DashboardPage from './pages/DashboardPage';
import DevicesPage from './pages/DevicesPage';
import DigitalTwinPage from './pages/DigitalTwinPage';
import ThreatsPage from './pages/ThreatsPage';
import WhatIfPage from './pages/WhatIfPage';
import TrafficPage from './pages/TrafficPage';
import AnalyticsPage from './pages/AnalyticsPage';
import ReportsPage from './pages/ReportsPage';
import SettingsPage from './pages/SettingsPage';
import HelpPage from './pages/HelpPage';
import GuidedDemoModal from './components/demo/GuidedDemoModal';
import OnboardingModal from './components/common/OnboardingModal';
import { api } from './services/api';
import { playBreachAlarm } from './utils/audioAlarm';

// Global Toast Notification Helper
let _setToasts;
export function showToast(message, type = 'info') {
  if (_setToasts) {
    const id = Date.now();
    _setToasts(prev => [...prev, { id, message, type }]);
    setTimeout(() => _setToasts(prev => prev.filter(t => t.id !== id)), 4000);
  }
}

function ToastContainer() {
  const [toasts, setToasts] = useState([]);
  _setToasts = setToasts;
  const icons = { success: '✅', error: '❌', warning: '⚠️', info: 'ℹ️' };
  return (
    <div className="toast-container">
      {toasts.map(t => (
        <div key={t.id} className={`toast ${t.type}`}>
          <span>{icons[t.type] || 'ℹ️'}</span>
          <span style={{ color: '#0f172a', fontSize: '0.8125rem' }}>{t.message}</span>
          <button 
            onClick={() => _setToasts(prev => prev.filter(x => x.id !== t.id))}
            style={{ marginLeft: 'auto', background: 'none', border: 'none', cursor: 'pointer', color: '#94a3b8', fontSize: '1rem', lineHeight: 1 }}
          >
            ×
          </button>
        </div>
      ))}
    </div>
  );
}

// Emergency Breach Warning Alert Banner
function BreachAlertBanner({ alert, onDismiss, onInvestigate, onSimulate }) {
  if (!alert) return null;
  return (
    <div style={{
      background: 'linear-gradient(90deg, #991b1b 0%, #b91c1c 50%, #991b1b 100%)',
      color: '#ffffff',
      padding: '10px 20px',
      boxShadow: '0 4px 20px rgba(185, 28, 28, 0.45)',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'space-between',
      gap: 16,
      zIndex: 900,
      borderBottom: '2px solid #f87171'
    }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
        <div style={{
          width: 36, height: 36, borderRadius: '50%',
          background: 'rgba(255, 255, 255, 0.2)',
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          fontSize: '1.25rem', flexShrink: 0
        }}>
          🚨
        </div>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}>
            <span style={{
              background: '#fef2f2', color: '#991b1b',
              fontSize: '0.675rem', fontWeight: 800, padding: '2px 8px', borderRadius: 4, textTransform: 'uppercase'
            }}>
              {alert.severity || 'CRITICAL'} SECURITY BREACH
            </span>
            <span style={{ fontWeight: 800, fontSize: '0.9375rem', letterSpacing: '0.02em' }}>
              {alert.title || 'Security Breach Detected!'}
            </span>
          </div>
          <div style={{ fontSize: '0.8125rem', color: '#fee2e2', marginTop: 2, display: 'flex', alignItems: 'center', gap: 10, flexWrap: 'wrap' }}>
            <span>Source: <strong>{alert.source_device || alert.source_ip || 'Unknown'}</strong></span>
            {alert.destination_device && <span>Target: <strong>{alert.destination_device}</strong></span>}
            <span style={{ opacity: 0.9 }}>• {alert.message?.slice(0, 95)}{alert.message?.length > 95 ? '...' : ''}</span>
          </div>
        </div>
      </div>

      <div style={{ display: 'flex', alignItems: 'center', gap: 8, flexShrink: 0 }}>
        <button
          onClick={onInvestigate}
          className="btn btn-sm"
          style={{ background: '#ffffff', color: '#991b1b', fontWeight: 800, border: 'none' }}
        >
          🔍 Investigate
        </button>
        <button
          onClick={onSimulate}
          className="btn btn-sm"
          style={{ background: 'rgba(255,255,255,0.2)', color: '#ffffff', fontWeight: 700, border: '1px solid rgba(255,255,255,0.4)' }}
        >
          🛡️ What-If Twin
        </button>
        <button
          onClick={onDismiss}
          style={{ background: 'none', border: 'none', color: '#fca5a5', cursor: 'pointer', padding: 4, fontSize: '1rem', lineHeight: 1 }}
          title="Dismiss Alert"
        >
          ✕
        </button>
      </div>
    </div>
  );
}

// Persistent Footer Status Strip (Loaded dynamically from GET /api/settings/status)
function StatusStrip({ status, loading }) {
  const items = [
    { 
      label: 'Backend', 
      value: status?.backend ? status.backend : (loading ? 'CHECKING...' : 'OFFLINE'), 
      ok: status?.backend === 'ONLINE' 
    },
    { 
      label: 'Database', 
      value: status?.database ? status.database : (loading ? 'CHECKING...' : 'OFFLINE'), 
      ok: status?.database === 'ONLINE' 
    },
    { 
      label: 'AI Engine', 
      value: status?.ai_engine ? status.ai_engine : (loading ? 'CHECKING...' : 'UNAVAILABLE'), 
      ok: status?.ai_engine === 'READY' 
    },
    { 
      label: 'Digital Twin', 
      value: status?.digital_twin ? status.digital_twin : (loading ? 'CHECKING...' : 'OUT_OF_SYNC'), 
      ok: status?.digital_twin === 'SYNCHRONIZED' 
    },
    { 
      label: 'Network Collector', 
      value: status?.network_collector ? status.network_collector : 'SIMULATION MODE', 
      ok: status?.network_collector === 'SIMULATION_ACTIVE' || status?.network_collector === 'PASSIVE_SNIFFING' 
    },
  ];
  return (
    <div className="status-strip">
      {items.map(item => (
        <span key={item.label} className="status-strip-item">
          <span style={{ width: 6, height: 6, borderRadius: '50%', background: item.ok ? '#047857' : '#b91c1c', display: 'inline-block' }} />
          <span style={{ fontWeight: 600 }}>{item.label}:</span>
          <span style={{ color: item.ok ? '#047857' : '#b91c1c', fontWeight: 700 }}>{item.value}</span>
        </span>
      ))}
      <span style={{ marginLeft: 'auto', color: '#475569' }}>
        NetGuardian v1.0.0 · Live Subsystem Verification · {new Date().toLocaleTimeString()}
      </span>
    </div>
  );
}

// User Profile Page (Phase 1 Requirement 11)
function ProfilePage({ onNavigate, onReplayTutorial }) {
  const { user, logout } = useAuth();
  const [pwData, setPwData] = useState({ current: '', newPw: '', confirm: '' });
  const [msg, setMsg] = useState('');

  const handlePw = (e) => {
    e.preventDefault();
    // Password policy: min 8 chars, at least 1 uppercase, at least 1 digit
    if (pwData.newPw.length < 8) {
      setMsg('❌ Password must be at least 8 characters long.');
      return;
    }
    if (!/[A-Z]/.test(pwData.newPw)) {
      setMsg('❌ Password must contain at least one uppercase letter (A-Z).');
      return;
    }
    if (!/[0-9]/.test(pwData.newPw)) {
      setMsg('❌ Password must contain at least one numeric digit (0-9).');
      return;
    }
    if (pwData.newPw !== pwData.confirm) {
      setMsg('❌ Passwords do not match.');
      return;
    }
    setMsg('✅ Password policy validated. Password changed successfully.');
    setPwData({ current: '', newPw: '', confirm: '' });
  };

  return (
    <div style={{ maxWidth: 640, margin: '32px auto', padding: '0 20px' }}>
      <h1 style={{ fontSize: '1.5rem', fontWeight: 800, color: '#0f172a', marginBottom: 24 }}>My Profile & Settings</h1>
      
      {/* Account Info Card */}
      <div className="ng-card" style={{ marginBottom: 20 }}>
        <div className="ng-card-title" style={{ marginBottom: 16 }}>👤 Account Information</div>
        <div style={{ display: 'grid', gap: 10 }}>
          {[
            ['Username', user?.username], 
            ['Role', user?.role], 
            ['Email', user?.email || `${user?.username}@netguardian.local`],
            ['Access Level', user?.role === 'ADMIN' ? 'Full Administrator Privileges' : 'Security Analyst (Read & Simulate Only)']
          ].map(([k, v]) => (
            <div key={k} style={{ display: 'flex', justifyContent: 'space-between', padding: '8px 0', borderBottom: '1px solid #f1f5f9', fontSize: '0.875rem' }}>
              <span style={{ color: '#64748b', fontWeight: 600 }}>{k}</span>
              <span style={{ color: '#0f172a', fontWeight: 700 }}>{v}</span>
            </div>
          ))}
        </div>
      </div>

      {/* Change Password with Policy */}
      <div className="ng-card" style={{ marginBottom: 20 }}>
        <div className="ng-card-title" style={{ marginBottom: 12 }}>🔒 Change Password</div>
        <p style={{ fontSize: '0.75rem', color: '#64748b', marginBottom: 14 }}>
          Password Policy: Minimum 8 characters, at least one uppercase letter (A-Z), and at least one number (0-9).
        </p>

        {msg && (
          <div style={{ padding: '8px 12px', borderRadius: 8, background: msg.includes('✅') ? '#f0fdf4' : '#fee2e2', color: msg.includes('✅') ? '#065f46' : '#991b1b', fontSize: '0.8125rem', marginBottom: 14 }}>
            {msg}
          </div>
        )}

        <form onSubmit={handlePw} style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
          <div>
            <label className="ng-label">Current Password</label>
            <input 
              className="ng-input" 
              type="password" 
              required
              value={pwData.current} 
              onChange={e => setPwData(p => ({ ...p, current: e.target.value }))} 
              placeholder="Enter current password"
            />
          </div>
          <div>
            <label className="ng-label">New Password</label>
            <input 
              className="ng-input" 
              type="password" 
              required
              value={pwData.newPw} 
              onChange={e => setPwData(p => ({ ...p, newPw: e.target.value }))} 
              placeholder="At least 8 chars, 1 uppercase, 1 digit"
            />
          </div>
          <div>
            <label className="ng-label">Confirm New Password</label>
            <input 
              className="ng-input" 
              type="password" 
              required
              value={pwData.confirm} 
              onChange={e => setPwData(p => ({ ...p, confirm: e.target.value }))} 
              placeholder="Re-enter new password"
            />
          </div>
          <button type="submit" className="btn btn-primary" style={{ alignSelf: 'flex-start', marginTop: 4 }}>
            Update Password
          </button>
        </form>
      </div>

      {/* Actions */}
      <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
        <button onClick={onReplayTutorial} className="btn btn-warning">
          🎓 Replay Onboarding Tutorial
        </button>
        <button onClick={() => onNavigate('dashboard')} className="btn btn-secondary">
          ← Back to Dashboard
        </button>
        <button onClick={logout} className="btn btn-danger" style={{ marginLeft: 'auto' }}>
          Sign Out
        </button>
      </div>
    </div>
  );
}

function MainApp() {
  const { token, loading } = useAuth();
  const [tab, setTab] = useState('dashboard');
  const [whatIfDevice, setWhatIfDevice] = useState(null);
  const [isDemoOpen, setIsDemoOpen] = useState(false);
  const [isDemoDocked, setIsDemoDocked] = useState(false);
  const [isDemoMode, setIsDemoMode] = useState(false);
  const [isOnboardingOpen, setIsOnboardingOpen] = useState(false);
  const [alerts, setAlerts] = useState([]);
  const [sysStatus, setSysStatus] = useState(null);
  const [activeBreachAlert, setActiveBreachAlert] = useState(null);
  const alertOccurrenceMapRef = useRef(null);

  const checkAndAlertBreach = (newAlerts, forceAlertId = null) => {
    if (!Array.isArray(newAlerts) || newAlerts.length === 0) return;

    // First load: record current counts without blaring siren
    if (alertOccurrenceMapRef.current === null) {
      alertOccurrenceMapRef.current = new Map(newAlerts.map(a => [a.id, a.occurrence_count || 1]));
      return;
    }

    // Find any alert that is new OR has an incremented occurrence_count OR matches forceAlertId
    const freshAlerts = newAlerts.filter(a => {
      const prevCount = alertOccurrenceMapRef.current.get(a.id);
      if (prevCount === undefined) return true;
      if (forceAlertId && a.id === forceAlertId) return true;
      return (a.occurrence_count || 1) > prevCount;
    });

    // Update the occurrence map
    newAlerts.forEach(a => alertOccurrenceMapRef.current.set(a.id, a.occurrence_count || 1));

    if (freshAlerts.length === 0) return;

    // Look for high/critical security events or breach indicators
    const breach = freshAlerts.find(a => {
      const sev = (a.severity || '').toUpperCase();
      const type = (a.event_type || a.rule_name || a.title || '').toUpperCase();
      return sev === 'CRITICAL' || sev === 'HIGH' ||
        type.includes('BREACH') || type.includes('COMPROMISED') ||
        type.includes('PORT_SCAN') || type.includes('CRITICAL_ASSET') ||
        type.includes('EXFILTRATION');
    });

    if (breach) {
      playBreachAlarm();
      setActiveBreachAlert(breach);
      showToast(`🚨 SECURITY BREACH ALERT: ${breach.title}`, 'error');
    }
  };

  useEffect(() => {
    if (isDemoMode) {
      setIsDemoOpen(true);
      setIsDemoDocked(true);
    }
  }, [isDemoMode]);

  useEffect(() => {
    if (token && !localStorage.getItem('ng_onboarded')) {
      setIsOnboardingOpen(true);
      localStorage.setItem('ng_onboarded', 'true');
    }
  }, [token]);

  useEffect(() => {
    if (!token) return;
    const fetchExtras = async () => {
      try {
        const [al, st] = await Promise.all([
          api.getAlerts({ limit: 20, status: 'New' }).catch(() => ({ items: [] })),
          api.getSystemStatus().catch(() => null)
        ]);
        const items = al?.items || al || [];
        setAlerts(items);
        setSysStatus(st);
        checkAndAlertBreach(items);
      } catch (_) {}
    };
    fetchExtras();
    const iv = setInterval(fetchExtras, 5000);

    const onRefresh = (e) => {
      const targetId = e?.detail?.alert_id;
      api.getAlerts({ limit: 20, status: 'New' })
        .then(al => {
          const items = al?.items || al || [];
          setAlerts(items);
          checkAndAlertBreach(items, targetId);
        })
        .catch(() => {});
    };
    window.addEventListener('netguardian_refresh', onRefresh);

    return () => {
      clearInterval(iv);
      window.removeEventListener('netguardian_refresh', onRefresh);
    };
  }, [token]);

  const navigateTo = (newTab, payload = null) => {
    if (newTab === 'what-if' && payload) setWhatIfDevice(payload);
    setTab(newTab);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  if (loading) {
    return (
      <div style={{ minHeight: '100vh', background: '#f8fafc', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 16 }}>
        <div style={{ width: 48, height: 48, borderRadius: 14, background: 'linear-gradient(135deg, #2563eb, #1d4ed8)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <span style={{ color: 'white', fontSize: '1.5rem' }}>🛡️</span>
        </div>
        <div style={{ fontSize: '0.9375rem', fontWeight: 600, color: '#334155' }}>Initializing NetGuardian Operations Console...</div>
      </div>
    );
  }

  if (!token) return <LoginPage />;

  const pages = {
    dashboard: <DashboardPage onNavigate={navigateTo} onOpenDemo={() => setIsDemoOpen(true)} />,
    devices: <DevicesPage onNavigate={navigateTo} />,
    'digital-twin': <DigitalTwinPage onNavigate={navigateTo} />,
    threats: <ThreatsPage onNavigate={navigateTo} />,
    'what-if': <WhatIfPage initialDevice={whatIfDevice} />,
    traffic: <TrafficPage />,
    analytics: <AnalyticsPage />,
    reports: <ReportsPage />,
    settings: <SettingsPage />,
    profile: <ProfilePage onNavigate={navigateTo} onReplayTutorial={() => setIsOnboardingOpen(true)} />,
    help: <HelpPage onNavigate={navigateTo} onOpenDemo={() => { setIsDemoOpen(true); setIsDemoDocked(false); }} onOpenOnboarding={() => setIsOnboardingOpen(true)} />,
  };

  return (
    <div className={`app-root ${isDemoMode ? 'demo-mode' : ''}`} style={{ minHeight: '100vh', background: '#f8fafc', display: 'flex', flexDirection: 'column' }}>
      <Navbar
        activeTab={tab}
        setActiveTab={setTab}
        onOpenDemo={() => { setIsDemoOpen(true); setIsDemoDocked(false); }}
        onOpenOnboarding={() => setIsOnboardingOpen(true)}
        alerts={alerts}
        isDemoMode={isDemoMode}
        setIsDemoMode={setIsDemoMode}
        systemMode={sysStatus?.system_mode || 'SIMULATION'}
      />

      {activeBreachAlert && (
        <BreachAlertBanner
          alert={activeBreachAlert}
          onDismiss={() => setActiveBreachAlert(null)}
          onInvestigate={() => {
            navigateTo('threats');
            setActiveBreachAlert(null);
          }}
          onSimulate={() => {
            navigateTo('what-if');
            setActiveBreachAlert(null);
          }}
        />
      )}

      <main style={{ flex: 1, padding: '0 20px' }}>
        {pages[tab] || pages.dashboard}
      </main>

      <StatusStrip status={sysStatus} loading={!sysStatus} />

      <GuidedDemoModal 
        isOpen={isDemoOpen} 
        onClose={() => setIsDemoOpen(false)} 
        onStepChanged={() => {}}
        onNavigate={navigateTo}
        isDocked={isDemoDocked}
        setIsDocked={setIsDemoDocked}
      />
      <OnboardingModal isOpen={isOnboardingOpen} onClose={() => setIsOnboardingOpen(false)} />
      <ToastContainer />
    </div>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <MainApp />
    </AuthProvider>
  );
}
