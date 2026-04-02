import React, { useState, useEffect, useCallback } from 'react';
import './App.css';

import StatusCards from './components/StatusCards';
import AppointmentMonitor from './components/AppointmentMonitor';
import ProfileManager from './components/ProfileManager';
import LogsViewer from './components/LogsViewer';
import SettingsPanel from './components/SettingsPanel';

const API_BASE = 'http://localhost:5000/api';

function App() {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [botStatus, setBotStatus] = useState('stopped');
  const [sessionStats, setSessionStats] = useState({
    slotsDetected: 0,
    bookingAttempts: 0,
    bookingSuccesses: 0,
    successRate: 0,
    uptime: '0h 0m',
  });
  const [toast, setToast] = useState(null);

  const showToast = (message, type = 'info') => {
    setToast({ message, type });
    setTimeout(() => setToast(null), 3500);
  };

  const fetchBotStatus = useCallback(async () => {
    try {
      const res = await fetch(`${API_BASE}/status`);
      const data = await res.json();
      setBotStatus(data.status);
    } catch (_) {}
  }, []);

  const fetchSessionStats = useCallback(async () => {
    try {
      const res = await fetch(`${API_BASE}/stats`);
      const data = await res.json();
      setSessionStats(data);
    } catch (_) {}
  }, []);

  useEffect(() => {
    fetchBotStatus();
    fetchSessionStats();
    const id = setInterval(() => {
      fetchBotStatus();
      fetchSessionStats();
    }, 5000);
    return () => clearInterval(id);
  }, [fetchBotStatus, fetchSessionStats]);

  const startBot = async (sourceCountry = 'AO', destCountry = 'BR') => {
    try {
      const res = await fetch(`${API_BASE}/start`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ source_country: sourceCountry, destination_country: destCountry }),
      });
      const data = await res.json();
      if (res.ok) {
        setBotStatus('running');
        showToast(`🚀 Bot started: ${sourceCountry} → ${destCountry}`, 'success');
      } else {
        showToast(`❌ ${data.error || 'Failed to start bot'}`, 'error');
      }
    } catch (e) {
      showToast('❌ Cannot connect to API server', 'error');
    }
  };

  const stopBot = async () => {
    try {
      const res = await fetch(`${API_BASE}/stop`, { method: 'POST' });
      const data = await res.json();
      if (res.ok) {
        setBotStatus('stopped');
        showToast('⏹ Bot stopped', 'info');
      } else {
        showToast(`❌ ${data.error || 'Failed to stop bot'}`, 'error');
      }
    } catch (e) {
      showToast('❌ Cannot connect to API server', 'error');
    }
  };

  const navItems = [
    { id: 'dashboard', label: 'Dashboard', icon: '📊' },
    { id: 'monitor',   label: 'Monitor',   icon: '🤖' },
    { id: 'profiles',  label: 'Profiles',  icon: '👥' },
    { id: 'logs',      label: 'Logs',      icon: '📋' },
    { id: 'settings',  label: 'Settings',  icon: '⚙️' },
  ];

  const renderContent = () => {
    switch (activeTab) {
      case 'dashboard':
        return (
          <div>
            <div className="mb-6">
              <h2 className="text-2xl font-bold" style={{ color: '#f1f5f9' }}>Overview</h2>
              <p style={{ color: '#64748b', fontSize: 14, marginTop: 4 }}>
                Real-time VFS appointment monitoring statistics
              </p>
            </div>
            <StatusCards stats={sessionStats} botStatus={botStatus} />
          </div>
        );
      case 'monitor':
        return <AppointmentMonitor onStart={startBot} onStop={stopBot} botStatus={botStatus} showToast={showToast} API_BASE={API_BASE} />;
      case 'profiles':
        return <ProfileManager showToast={showToast} API_BASE={API_BASE} />;
      case 'logs':
        return <LogsViewer showToast={showToast} API_BASE={API_BASE} />;
      case 'settings':
        return <SettingsPanel showToast={showToast} API_BASE={API_BASE} />;
      default:
        return null;
    }
  };

  return (
    <div className="app-bg" style={{ display: 'flex' }}>
      {/* Sidebar */}
      <aside className="sidebar">
        <div style={{ padding: '24px 20px', borderBottom: '1px solid rgba(255,255,255,0.06)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
            <div style={{
              width: 40, height: 40, borderRadius: 10,
              background: 'linear-gradient(135deg, #3b82f6, #6366f1)',
              display: 'flex', alignItems: 'center', justifyContent: 'center',
              fontSize: 20,
            }}>🌍</div>
            <div>
              <div style={{ fontWeight: 700, fontSize: 15, color: '#f1f5f9' }}>VFS Bot</div>
              <div style={{ fontSize: 11, color: '#64748b' }}>Angola → BR / PT</div>
            </div>
          </div>
        </div>

        <nav style={{ padding: '16px 12px', flex: 1 }}>
          {navItems.map(item => (
            <button
              key={item.id}
              className={`nav-item ${activeTab === item.id ? 'active' : ''}`}
              onClick={() => setActiveTab(item.id)}
            >
              <span className="nav-icon">{item.icon}</span>
              {item.label}
            </button>
          ))}
        </nav>

        {/* Bot status in sidebar */}
        <div style={{ padding: '16px 20px', borderTop: '1px solid rgba(255,255,255,0.06)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 12 }}>
            <span className={`status-dot ${botStatus}`}></span>
            <span style={{ fontSize: 13, color: '#94a3b8' }}>
              {botStatus === 'running' ? 'Bot Running' : 'Bot Stopped'}
            </span>
          </div>
          {botStatus !== 'running' ? (
            <button className="btn-success" style={{ width: '100%', justifyContent: 'center' }} onClick={() => startBot()}>
              ▶ Start Bot
            </button>
          ) : (
            <button className="btn-danger" style={{ width: '100%', justifyContent: 'center' }} onClick={stopBot}>
              ⏹ Stop Bot
            </button>
          )}
        </div>
      </aside>

      {/* Main */}
      <div className="main-content" style={{ flex: 1 }}>
        {/* Topbar */}
        <div className="topbar">
          <div style={{ flex: 1 }}>
            <span style={{ fontWeight: 600, fontSize: 16, color: '#f1f5f9' }}>
              {navItems.find(n => n.id === activeTab)?.icon}{' '}
              {navItems.find(n => n.id === activeTab)?.label}
            </span>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
            <span className="route-pill">🇦🇴 AO → 🇧🇷 BR</span>
            <span className="route-pill">🇦🇴 AO → 🇵🇹 PT</span>
            <div style={{
              width: 36, height: 36, borderRadius: '50%',
              background: 'linear-gradient(135deg,#3b82f6,#6366f1)',
              display: 'flex', alignItems: 'center', justifyContent: 'center',
              fontSize: 16,
            }}>👤</div>
          </div>
        </div>

        {/* Page content */}
        <div className="page-content">
          {renderContent()}
        </div>
      </div>

      {/* Toast */}
      {toast && (
        <div style={{
          position: 'fixed', bottom: 24, right: 24,
          padding: '14px 20px', borderRadius: 12,
          background: toast.type === 'success' ? 'rgba(16,185,129,0.95)'
                    : toast.type === 'error'   ? 'rgba(239,68,68,0.95)'
                    : 'rgba(59,130,246,0.95)',
          color: 'white',
          fontWeight: 600, fontSize: 14,
          boxShadow: '0 8px 32px rgba(0,0,0,0.4)',
          zIndex: 200,
          animation: 'slideUp 0.2s ease',
          maxWidth: 360,
        }}>
          {toast.message}
        </div>
      )}
    </div>
  );
}

export default App;