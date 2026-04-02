import React, { useState, useEffect, useCallback } from 'react';

const SECTION_LABELS = {
  'vfs-credential': '🔑 VFS Credentials',
  'notification':   '🔔 Notifications',
  'telegram':       '📨 Telegram',
  'email':          '📧 Email',
  'twilio':         '📱 Twilio SMS',
  'captcha':        '🤖 Captcha',
  'proxy':          '🌐 Proxy',
  'browser':        '🖥 Browser',
  'default':        '⚙️ General',
  'angola_brazil':  '🇦🇴→🇧🇷 Angola/Brazil',
  'angola_portugal':'🇦🇴→🇵🇹 Angola/Portugal',
};

const MASKED_KEYS = ['password', 'auth_token', 'api_key', 'bot_token'];

export default function SettingsPanel({ showToast, API_BASE }) {
  const [config, setConfig] = useState({});
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [activeSection, setActiveSection] = useState(null);
  const [showValues, setShowValues] = useState({});

  const fetchConfig = useCallback(async () => {
    try {
      const res = await fetch(`${API_BASE}/config`);
      const data = await res.json();
      setConfig(data);
      if (Object.keys(data).length > 0 && !activeSection) {
        setActiveSection(Object.keys(data)[0]);
      }
    } catch {
      showToast('❌ Failed to load config', 'error');
    } finally {
      setLoading(false);
    }
  }, [API_BASE, showToast, activeSection]);

  useEffect(() => { fetchConfig(); }, [fetchConfig]);

  const handleChange = (section, key, value) => {
    setConfig(prev => ({
      ...prev,
      [section]: { ...prev[section], [key]: value },
    }));
  };

  const handleSave = async () => {
    setSaving(true);
    try {
      const res = await fetch(`${API_BASE}/config`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(config),
      });
      if (res.ok) {
        showToast('✅ Configuration saved!', 'success');
      } else {
        showToast('❌ Failed to save config', 'error');
      }
    } catch {
      showToast('❌ Failed to save config', 'error');
    }
    setSaving(false);
  };

  const isMasked = (key) => MASKED_KEYS.some(k => key.toLowerCase().includes(k));

  const sections = Object.keys(config);

  if (loading) {
    return <div className="glass" style={{ padding: 48, textAlign: 'center', color: '#64748b' }}>Loading configuration…</div>;
  }

  if (sections.length === 0) {
    return (
      <div className="glass" style={{ padding: 64, textAlign: 'center' }}>
        <div style={{ fontSize: 48, marginBottom: 12 }}>⚙️</div>
        <div style={{ color: '#94a3b8', fontWeight: 600 }}>No configuration found</div>
        <div style={{ color: '#64748b', fontSize: 14, marginTop: 8 }}>Check that config/config.ini exists</div>
      </div>
    );
  }

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
        <div>
          <h2 style={{ fontSize: 22, fontWeight: 700, color: '#f1f5f9' }}>Settings</h2>
          <p style={{ color: '#64748b', fontSize: 14, marginTop: 4 }}>Edit and save your bot configuration</p>
        </div>
        <button className="btn-primary" onClick={handleSave} disabled={saving}>
          {saving ? '⏳ Saving…' : '💾 Save Changes'}
        </button>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '220px 1fr', gap: 20 }}>
        {/* Section sidebar */}
        <div className="glass" style={{ padding: 12, height: 'fit-content' }}>
          {sections.map(section => (
            <button
              key={section}
              onClick={() => setActiveSection(section)}
              style={{
                width: '100%', textAlign: 'left', padding: '10px 14px',
                borderRadius: 8, border: 'none', cursor: 'pointer',
                background: activeSection === section ? 'rgba(59,130,246,0.15)' : 'transparent',
                color: activeSection === section ? '#60a5fa' : '#94a3b8',
                fontWeight: activeSection === section ? 600 : 400,
                fontSize: 13, marginBottom: 2, transition: 'all 0.15s',
              }}
            >
              {SECTION_LABELS[section] || `⚙️ ${section}`}
            </button>
          ))}
        </div>

        {/* Fields */}
        <div className="glass" style={{ padding: 28 }}>
          {activeSection && config[activeSection] && (
            <>
              <h3 style={{ fontWeight: 700, fontSize: 16, color: '#f1f5f9', marginBottom: 24 }}>
                {SECTION_LABELS[activeSection] || activeSection}
              </h3>
              <div style={{ display: 'grid', gap: 18 }}>
                {Object.entries(config[activeSection]).map(([key, val]) => {
                  const masked = isMasked(key);
                  const showKey = `${activeSection}.${key}`;
                  return (
                    <div key={key}>
                      <label style={{
                        fontSize: 12, fontWeight: 600, color: '#64748b',
                        textTransform: 'uppercase', letterSpacing: '0.6px',
                        display: 'flex', alignItems: 'center', gap: 6, marginBottom: 6,
                      }}>
                        {key.replace(/_/g, ' ')}
                        {masked && (
                          <button
                            type="button"
                            onClick={() => setShowValues(v => ({ ...v, [showKey]: !v[showKey] }))}
                            style={{ background: 'none', border: 'none', cursor: 'pointer', color: '#64748b', fontSize: 13 }}
                          >
                            {showValues[showKey] ? '🙈' : '👁'}
                          </button>
                        )}
                      </label>
                      {val === 'true' || val === 'false' ? (
                        <select
                          className="input-field"
                          value={val}
                          onChange={e => handleChange(activeSection, key, e.target.value)}
                        >
                          <option value="true">true</option>
                          <option value="false">false</option>
                        </select>
                      ) : (
                        <input
                          className="input-field"
                          type={masked && !showValues[showKey] ? 'password' : 'text'}
                          value={val}
                          onChange={e => handleChange(activeSection, key, e.target.value)}
                          placeholder={masked ? '(hidden)' : ''}
                        />
                      )}
                    </div>
                  );
                })}
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
