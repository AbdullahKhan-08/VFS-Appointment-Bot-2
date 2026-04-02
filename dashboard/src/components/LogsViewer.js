import React, { useState, useEffect, useRef, useCallback } from 'react';

const LEVEL_COLORS = {
  INFO:     'badge-info',
  WARNING:  'badge-warn',
  ERROR:    'badge-error',
  CRITICAL: 'badge-error',
  DEBUG:    'badge-debug',
};

const LOG_LEVELS = ['ALL', 'INFO', 'WARNING', 'ERROR', 'CRITICAL', 'DEBUG'];

export default function LogsViewer({ showToast, API_BASE }) {
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('ALL');
  const [autoRefresh, setAutoRefresh] = useState(true);
  const [search, setSearch] = useState('');
  const bottomRef = useRef(null);

  const fetchLogs = useCallback(async () => {
    try {
      const res = await fetch(`${API_BASE}/logs?limit=200`);
      const data = await res.json();
      setLogs(data.logs || []);
    } catch {
      // silently fail on auto-refresh
    } finally {
      setLoading(false);
    }
  }, [API_BASE]);

  useEffect(() => {
    fetchLogs();
    if (!autoRefresh) return;
    const id = setInterval(fetchLogs, 4000);
    return () => clearInterval(id);
  }, [fetchLogs, autoRefresh]);

  // Auto-scroll to bottom on new logs
  useEffect(() => {
    if (autoRefresh && bottomRef.current) {
      bottomRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [logs, autoRefresh]);

  const handleExport = async (fmt) => {
    try {
      const res = await fetch(`${API_BASE}/logs/export?format=${fmt}`);
      if (!res.ok) { showToast('❌ Export failed', 'error'); return; }
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url; a.download = `vfs_logs.${fmt}`; a.click();
      URL.revokeObjectURL(url);
      showToast(`✅ Logs exported as ${fmt.toUpperCase()}`, 'success');
    } catch {
      showToast('❌ Export failed', 'error');
    }
  };

  const filtered = logs.filter(log => {
    const matchLevel = filter === 'ALL' || log.level === filter;
    const matchSearch = !search || log.message?.toLowerCase().includes(search.toLowerCase())
      || log.event_type?.toLowerCase().includes(search.toLowerCase());
    return matchLevel && matchSearch;
  });

  const formatTime = (ts) => {
    if (!ts) return '—';
    try { return new Date(ts).toLocaleTimeString(); } catch { return ts; }
  };

  return (
    <div>
      {/* Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20, flexWrap: 'wrap', gap: 12 }}>
        <div>
          <h2 style={{ fontSize: 22, fontWeight: 700, color: '#f1f5f9' }}>Live Logs</h2>
          <p style={{ color: '#64748b', fontSize: 14, marginTop: 4 }}>{filtered.length} entries</p>
        </div>
        <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
          <button
            className={autoRefresh ? 'btn-primary' : 'btn-ghost'}
            style={{ padding: '8px 14px', fontSize: 13 }}
            onClick={() => setAutoRefresh(v => !v)}
          >
            {autoRefresh ? '⏸ Pause' : '▶ Live'}
          </button>
          <button className="btn-ghost" style={{ padding: '8px 14px', fontSize: 13 }} onClick={() => handleExport('csv')}>
            ⬇ CSV
          </button>
          <button className="btn-ghost" style={{ padding: '8px 14px', fontSize: 13 }} onClick={() => handleExport('json')}>
            ⬇ JSON
          </button>
          <button className="btn-ghost" style={{ padding: '8px 14px', fontSize: 13 }} onClick={() => { setLogs([]); showToast('Logs cleared (display only)', 'info'); }}>
            🗑 Clear
          </button>
        </div>
      </div>

      {/* Filters */}
      <div className="glass" style={{ padding: '14px 20px', marginBottom: 16, display: 'flex', gap: 12, alignItems: 'center', flexWrap: 'wrap' }}>
        <div style={{ flex: 1, minWidth: 200 }}>
          <input
            className="input-field"
            placeholder="🔍 Search logs..."
            value={search}
            onChange={e => setSearch(e.target.value)}
            style={{ height: 38 }}
          />
        </div>
        <div className="tab-nav" style={{ flexShrink: 0 }}>
          {LOG_LEVELS.map(lvl => (
            <button
              key={lvl}
              className={`tab-btn ${filter === lvl ? 'active' : ''}`}
              style={{ padding: '6px 12px', fontSize: 12 }}
              onClick={() => setFilter(lvl)}
            >
              {lvl}
            </button>
          ))}
        </div>
      </div>

      {/* Logs container */}
      <div className="glass" style={{ padding: 16, height: 520, overflowY: 'auto' }}>
        {loading ? (
          <div style={{ textAlign: 'center', color: '#64748b', padding: 40 }}>Loading logs…</div>
        ) : filtered.length === 0 ? (
          <div style={{ textAlign: 'center', color: '#64748b', padding: 40 }}>
            <div style={{ fontSize: 36, marginBottom: 12 }}>📋</div>
            No logs yet. Start the bot to see activity here.
          </div>
        ) : (
          filtered.map((log, i) => (
            <div key={i} className={`log-entry ${log.level}`}>
              <span style={{ color: '#475569', fontSize: 11, whiteSpace: 'nowrap', flexShrink: 0 }}>
                {formatTime(log.timestamp)}
              </span>
              <span className={`badge ${LEVEL_COLORS[log.level] || 'badge-debug'}`} style={{ flexShrink: 0 }}>
                {log.level}
              </span>
              <span style={{ color: '#64748b', fontSize: 11, flexShrink: 0 }}>
                [{log.event_type}]
              </span>
              <span style={{ flex: 1, color: '#cbd5e1' }}>{log.message}</span>
              {log.source_country && (
                <span style={{ fontSize: 11, color: '#475569', flexShrink: 0 }}>
                  {log.source_country}→{log.destination_country}
                </span>
              )}
            </div>
          ))
        )}
        <div ref={bottomRef} />
      </div>
    </div>
  );
}
