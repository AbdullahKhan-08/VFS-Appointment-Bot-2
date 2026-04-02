import React from 'react';

const STAT_CONFIG = [
  { key: 'slotsDetected',    label: 'Slots Detected',       icon: '🎯', color: 'blue',   suffix: '' },
  { key: 'bookingAttempts',  label: 'Booking Attempts',     icon: '🔄', color: 'yellow', suffix: '' },
  { key: 'bookingSuccesses', label: 'Successful Bookings',  icon: '✅', color: 'green',  suffix: '' },
  { key: 'successRate',      label: 'Success Rate',         icon: '📈', color: 'purple', suffix: '%' },
  { key: 'uptime',           label: 'Uptime',               icon: '⏱️', color: 'indigo', suffix: '' },
  { key: '__status__',       label: 'Bot Status',           icon: null, color: 'red',    suffix: '' },
];

const StatusCards = ({ stats, botStatus }) => {
  return (
    <div style={{
      display: 'grid',
      gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))',
      gap: 20,
      marginBottom: 32,
    }}>
      {STAT_CONFIG.map((cfg) => {
        const isStatus = cfg.key === '__status__';
        const isRunning = botStatus === 'running';
        const value = isStatus
          ? (isRunning ? 'Running' : 'Stopped')
          : (stats[cfg.key] !== undefined ? `${stats[cfg.key]}${cfg.suffix}` : `—`);
        const icon = isStatus ? (isRunning ? '🟢' : '🔴') : cfg.icon;
        const color = isStatus ? (isRunning ? 'green' : 'red') : cfg.color;

        return (
          <div key={cfg.key} className={`stat-card ${color}`}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
              <div>
                <div style={{ fontSize: 12, fontWeight: 500, color: '#64748b', textTransform: 'uppercase', letterSpacing: '0.6px', marginBottom: 10 }}>
                  {cfg.label}
                </div>
                <div style={{ fontSize: 28, fontWeight: 800, color: '#f1f5f9', lineHeight: 1 }}>
                  {value}
                </div>
              </div>
              <div style={{ fontSize: 28, lineHeight: 1 }}>{icon}</div>
            </div>
          </div>
        );
      })}
    </div>
  );
};

export default StatusCards;