import React, { useState } from 'react';

const COUNTRIES = [
  { source: 'AO', dest: 'BR', label: 'Angola → Brazil',   flag: '🇦🇴 → 🇧🇷' },
  { source: 'AO', dest: 'PT', label: 'Angola → Portugal', flag: '🇦🇴 → 🇵🇹' },
];

export default function AppointmentMonitor({ onStart, onStop, botStatus, showToast, API_BASE }) {
  const [selectedRoute, setSelectedRoute] = useState(COUNTRIES[0]);
  const [starting, setStarting] = useState(false);

  const handleStart = async () => {
    setStarting(true);
    await onStart(selectedRoute.source, selectedRoute.dest);
    setStarting(false);
  };

  const isRunning = botStatus === 'running';

  return (
    <div>
      <div className="mb-6">
        <h2 className="text-2xl font-bold" style={{ color: '#f1f5f9' }}>Bot Monitor</h2>
        <p style={{ color: '#64748b', fontSize: 14, marginTop: 4 }}>
          Control and configure the appointment monitoring bot
        </p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 20 }}>
        {/* Control Panel */}
        <div className="glass" style={{ padding: 28 }}>
          <h3 style={{ fontWeight: 700, fontSize: 16, color: '#f1f5f9', marginBottom: 20 }}>
            🤖 Bot Control
          </h3>

          {/* Route selector */}
          <div style={{ marginBottom: 20 }}>
            <label style={{ fontSize: 12, fontWeight: 600, color: '#64748b', textTransform: 'uppercase', letterSpacing: '0.6px', display: 'block', marginBottom: 8 }}>
              Route
            </label>
            <div style={{ display: 'flex', gap: 10 }}>
              {COUNTRIES.map(c => (
                <button
                  key={c.dest}
                  onClick={() => setSelectedRoute(c)}
                  disabled={isRunning}
                  style={{
                    flex: 1, padding: '10px 14px', borderRadius: 10, cursor: isRunning ? 'not-allowed' : 'pointer',
                    border: selectedRoute.dest === c.dest
                      ? '1px solid rgba(99,102,241,0.6)'
                      : '1px solid rgba(255,255,255,0.08)',
                    background: selectedRoute.dest === c.dest
                      ? 'rgba(99,102,241,0.15)'
                      : 'rgba(255,255,255,0.04)',
                    color: selectedRoute.dest === c.dest ? '#a5b4fc' : '#64748b',
                    fontWeight: 600, fontSize: 13, transition: 'all 0.2s',
                  }}
                >
                  {c.flag}
                </button>
              ))}
            </div>
          </div>

          {/* Status */}
          <div style={{
            padding: '16px 20px', borderRadius: 12,
            background: isRunning ? 'rgba(16,185,129,0.08)' : 'rgba(239,68,68,0.08)',
            border: `1px solid ${isRunning ? 'rgba(16,185,129,0.25)' : 'rgba(239,68,68,0.25)'}`,
            marginBottom: 20, display: 'flex', alignItems: 'center', gap: 12,
          }}>
            <span className={`status-dot ${botStatus}`}></span>
            <div>
              <div style={{ fontWeight: 700, fontSize: 15, color: isRunning ? '#34d399' : '#f87171' }}>
                {isRunning ? 'Bot is Running' : 'Bot is Stopped'}
              </div>
              <div style={{ fontSize: 12, color: '#64748b', marginTop: 2 }}>
                {isRunning
                  ? `Monitoring ${selectedRoute.label}`
                  : 'Select a route and click Start Bot'}
              </div>
            </div>
          </div>

          {/* Buttons */}
          <div style={{ display: 'flex', gap: 10 }}>
            <button
              className="btn-success"
              style={{ flex: 1, justifyContent: 'center' }}
              disabled={isRunning || starting}
              onClick={handleStart}
            >
              {starting ? '⏳ Starting...' : '▶ Start Bot'}
            </button>
            <button
              className="btn-danger"
              style={{ flex: 1, justifyContent: 'center' }}
              disabled={!isRunning}
              onClick={onStop}
            >
              ⏹ Stop Bot
            </button>
          </div>
        </div>

        {/* Info Panel */}
        <div className="glass" style={{ padding: 28 }}>
          <h3 style={{ fontWeight: 700, fontSize: 16, color: '#f1f5f9', marginBottom: 20 }}>
            📌 Route Details
          </h3>
          <RouteInfo route={selectedRoute} />
        </div>
      </div>

      {/* Features */}
      <div className="glass" style={{ padding: 28, marginTop: 20 }}>
        <h3 style={{ fontWeight: 700, fontSize: 16, color: '#f1f5f9', marginBottom: 20 }}>
          ✨ Bot Capabilities
        </h3>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(220px, 1fr))', gap: 14 }}>
          {[
            { icon: '🔄', label: 'Smart Retry Logic', desc: 'Auto-retry on failures with exponential backoff' },
            { icon: '🕵️', label: 'Stealth Mode', desc: 'Human-like browsing patterns & mouse movements' },
            { icon: '🌐', label: 'Proxy Rotation', desc: 'Automatic IP rotation to avoid detection' },
            { icon: '🔔', label: 'Notifications', desc: 'Email, Telegram & SMS instant alerts' },
            { icon: '👥', label: 'Multi-Profile', desc: 'Manage and book for multiple applicants' },
            { icon: '📊', label: 'Analytics', desc: 'Real-time success rate and performance metrics' },
          ].map((f, i) => (
            <div key={i} style={{
              padding: '14px 16px', borderRadius: 10,
              background: 'rgba(255,255,255,0.04)',
              border: '1px solid rgba(255,255,255,0.06)',
            }}>
              <div style={{ fontSize: 22, marginBottom: 6 }}>{f.icon}</div>
              <div style={{ fontWeight: 600, fontSize: 13, color: '#e2e8f0', marginBottom: 4 }}>{f.label}</div>
              <div style={{ fontSize: 12, color: '#64748b' }}>{f.desc}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

function RouteInfo({ route }) {
  const details = {
    BR: {
      visaTypes: ['Tourist', 'Business', 'Student', 'Work'],
      centers: ['Luanda', 'Huambo'],
      processing: '15–30 days',
      flag: '🇧🇷',
    },
    PT: {
      visaTypes: ['Tourist', 'Business', 'Student', 'Work'],
      centers: ['Lisbon', 'Porto'],
      processing: '10–20 days',
      flag: '🇵🇹',
    },
  };
  const d = details[route.dest];
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
      <div style={{ fontSize: 40, textAlign: 'center', padding: '10px 0' }}>
        🇦🇴 → {d.flag}
      </div>
      <Detail label="Destination" value={route.label} />
      <Detail label="Visa Types" value={d.visaTypes.join(', ')} />
      <Detail label="Appointment Centers" value={d.centers.join(', ')} />
      <Detail label="Processing Time" value={d.processing} />
    </div>
  );
}

function Detail({ label, value }) {
  return (
    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 12 }}>
      <span style={{ fontSize: 12, color: '#64748b', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.5px', whiteSpace: 'nowrap' }}>{label}</span>
      <span style={{ fontSize: 13, color: '#cbd5e1', fontWeight: 500, textAlign: 'right' }}>{value}</span>
    </div>
  );
}
