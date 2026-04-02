import React, { useState, useEffect, useCallback, useRef } from 'react';

const EMPTY_FORM = {
  profile_id: '',
  full_name: '',
  passport_number: '',
  date_of_birth: '',
  passport_expiry: '',
  nationality: 'Angolan',
  email: '',
  phone: '',
  priority: 'normal',
};

export default function ProfileManager({ showToast, API_BASE }) {
  const [profiles, setProfiles] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [form, setForm] = useState(EMPTY_FORM);
  const [saving, setSaving] = useState(false);
  const [deleteId, setDeleteId] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [importResult, setImportResult] = useState(null);
  const fileInputRef = useRef(null);

  const fetchProfiles = useCallback(async () => {
    try {
      const res = await fetch(`${API_BASE}/profiles`);
      const data = await res.json();
      setProfiles(data.profiles || []);
    } catch {
      showToast('❌ Failed to load profiles', 'error');
    } finally {
      setLoading(false);
    }
  }, [API_BASE, showToast]);

  useEffect(() => { fetchProfiles(); }, [fetchProfiles]);

  const handleSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    try {
      const payload = { ...form, profile_id: form.profile_id || `profile_${Date.now()}` };
      const res = await fetch(`${API_BASE}/profiles`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      if (res.ok) {
        showToast('✅ Profile saved successfully', 'success');
        setShowModal(false);
        setForm(EMPTY_FORM);
        fetchProfiles();
      } else {
        showToast(`❌ ${data.error || 'Failed to save'}`, 'error');
      }
    } catch {
      showToast('❌ Failed to save profile', 'error');
    }
    setSaving(false);
  };

  const handleDelete = async (id) => {
    try {
      const res = await fetch(`${API_BASE}/profiles/${id}`, { method: 'DELETE' });
      if (res.ok) {
        showToast('🗑 Profile deleted', 'info');
        fetchProfiles();
      } else {
        showToast('❌ Failed to delete', 'error');
      }
    } catch {
      showToast('❌ Failed to delete', 'error');
    }
    setDeleteId(null);
  };

  const handleCSVUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    setUploading(true);
    setImportResult(null);
    try {
      const formData = new FormData();
      formData.append('file', file);
      const res = await fetch(`${API_BASE}/profiles/import/csv`, {
        method: 'POST',
        body: formData,
      });
      const data = await res.json();
      if (res.ok) {
        setImportResult(data);
        showToast(`✅ ${data.message}`, 'success');
        fetchProfiles();
      } else {
        showToast(`❌ ${data.error || 'Import failed'}`, 'error');
      }
    } catch {
      showToast('❌ CSV upload failed', 'error');
    }
    setUploading(false);
    e.target.value = '';
  };

  const downloadTemplate = () => {
    window.open(`${API_BASE}/profiles/template/csv`, '_blank');
  };

  const exportProfiles = () => {
    window.open(`${API_BASE}/profiles/export/csv`, '_blank');
  };

  return (
    <div>
      {/* Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20, flexWrap: 'wrap', gap: 12 }}>
        <div>
          <h2 style={{ fontSize: 22, fontWeight: 700, color: '#f1f5f9' }}>Profiles</h2>
          <p style={{ color: '#64748b', fontSize: 14, marginTop: 4 }}>
            {profiles.length} applicant{profiles.length !== 1 ? 's' : ''} registered
          </p>
        </div>
        <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
          <button className="btn-ghost" onClick={downloadTemplate} style={{ fontSize: 13 }}>
            ⬇ CSV Template
          </button>
          <button className="btn-ghost" onClick={exportProfiles} style={{ fontSize: 13 }}>
            ⬆ Export CSV
          </button>
          <button className="btn-primary" onClick={() => { setForm(EMPTY_FORM); setShowModal(true); }}>
            + Add Profile
          </button>
        </div>
      </div>

      {/* Bulk CSV Upload Panel */}
      <div className="glass" style={{ padding: 20, marginBottom: 20 }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: 12 }}>
          <div>
            <div style={{ fontWeight: 600, fontSize: 15, color: '#f1f5f9', marginBottom: 4 }}>
              📤 Bulk CSV Upload
            </div>
            <div style={{ fontSize: 13, color: '#64748b' }}>
              Upload a CSV file to import multiple applicant profiles at once.{' '}
              <button onClick={downloadTemplate} style={{ background: 'none', border: 'none', color: '#60a5fa', cursor: 'pointer', fontSize: 13, padding: 0 }}>
                Download template
              </button>{' '}to see the required format.
            </div>
          </div>
          <div style={{ display: 'flex', gap: 10, alignItems: 'center' }}>
            <input
              type="file"
              accept=".csv"
              ref={fileInputRef}
              style={{ display: 'none' }}
              onChange={handleCSVUpload}
            />
            <button
              className="btn-success"
              onClick={() => fileInputRef.current?.click()}
              disabled={uploading}
            >
              {uploading ? '⏳ Importing…' : '📂 Choose CSV File'}
            </button>
          </div>
        </div>

        {/* Import result */}
        {importResult && (
          <div style={{ marginTop: 14, padding: '12px 16px', borderRadius: 10, background: 'rgba(16,185,129,0.1)', border: '1px solid rgba(16,185,129,0.2)' }}>
            <div style={{ fontWeight: 600, color: '#34d399', marginBottom: 6 }}>
              ✅ Import Complete
            </div>
            <div style={{ fontSize: 13, color: '#94a3b8' }}>
              Imported: <strong style={{ color: '#6ee7b7' }}>{importResult.imported}</strong> &nbsp;|&nbsp;
              Skipped: <strong style={{ color: '#fcd34d' }}>{importResult.skipped}</strong>
            </div>
            {importResult.errors && importResult.errors.length > 0 && (
              <div style={{ marginTop: 8 }}>
                {importResult.errors.map((err, i) => (
                  <div key={i} style={{ fontSize: 12, color: '#fca5a5' }}>⚠ {err}</div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* CSV format hint */}
        <div style={{ marginTop: 12, padding: '10px 14px', borderRadius: 8, background: 'rgba(255,255,255,0.03)', border: '1px solid rgba(255,255,255,0.06)' }}>
          <div style={{ fontFamily: 'monospace', fontSize: 11, color: '#475569' }}>
            Required columns: <span style={{ color: '#93c5fd' }}>full_name, passport_number, date_of_birth, passport_expiry, nationality, email, phone</span>
            &nbsp;| Optional: <span style={{ color: '#86efac' }}>profile_id, priority</span>
          </div>
        </div>
      </div>

      {/* Profiles table */}
      {loading ? (
        <div className="glass" style={{ padding: 48, textAlign: 'center', color: '#64748b' }}>Loading profiles…</div>
      ) : profiles.length === 0 ? (
        <div className="glass" style={{ padding: 64, textAlign: 'center' }}>
          <div style={{ fontSize: 48, marginBottom: 16 }}>👥</div>
          <div style={{ fontWeight: 600, color: '#94a3b8', marginBottom: 8 }}>No profiles yet</div>
          <div style={{ color: '#64748b', fontSize: 14, marginBottom: 20 }}>
            Add profiles manually or upload a CSV file above
          </div>
          <button className="btn-primary" onClick={() => { setForm(EMPTY_FORM); setShowModal(true); }}>
            + Add First Profile
          </button>
        </div>
      ) : (
        <div className="glass" style={{ overflow: 'hidden' }}>
          <table className="data-table">
            <thead>
              <tr>
                <th>Name</th>
                <th>Passport</th>
                <th>DOB</th>
                <th>Expiry</th>
                <th>Nationality</th>
                <th>Email</th>
                <th>Priority</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {profiles.map(p => (
                <tr key={p.profile_id}>
                  <td>
                    <div style={{ fontWeight: 600, color: '#f1f5f9' }}>{p.full_name}</div>
                    <div style={{ fontSize: 11, color: '#475569' }}>{p.profile_id}</div>
                  </td>
                  <td style={{ fontFamily: 'monospace', color: '#93c5fd' }}>{p.passport_number}</td>
                  <td style={{ color: '#94a3b8', fontSize: 13 }}>{p.date_of_birth || '—'}</td>
                  <td style={{ color: '#94a3b8', fontSize: 13 }}>{p.passport_expiry || '—'}</td>
                  <td>{p.nationality}</td>
                  <td style={{ color: '#64748b', fontSize: 13 }}>{p.email}</td>
                  <td>
                    <span className={`badge ${p.priority === 'high' ? 'badge-error' : 'badge-info'}`}>
                      {p.priority}
                    </span>
                  </td>
                  <td>
                    <button
                      className="btn-ghost"
                      style={{ padding: '6px 12px', fontSize: 12 }}
                      onClick={() => setDeleteId(p.profile_id)}
                    >
                      🗑
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Add Profile Modal */}
      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal-box" onClick={e => e.stopPropagation()}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
              <h3 style={{ fontWeight: 700, fontSize: 18, color: '#f1f5f9' }}>Add Applicant Profile</h3>
              <button onClick={() => setShowModal(false)} style={{ background: 'none', border: 'none', color: '#64748b', cursor: 'pointer', fontSize: 20 }}>✕</button>
            </div>
            <form onSubmit={handleSave}>
              <div style={{ display: 'grid', gap: 14 }}>
                <FormRow label="Full Name *">
                  <input className="input-field" required value={form.full_name} onChange={e => setForm(f => ({ ...f, full_name: e.target.value }))} placeholder="João Manuel Silva" />
                </FormRow>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
                  <FormRow label="Passport Number *">
                    <input className="input-field" required value={form.passport_number} onChange={e => setForm(f => ({ ...f, passport_number: e.target.value }))} placeholder="AO123456789" />
                  </FormRow>
                  <FormRow label="Nationality">
                    <input className="input-field" value={form.nationality} onChange={e => setForm(f => ({ ...f, nationality: e.target.value }))} placeholder="Angolan" />
                  </FormRow>
                </div>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
                  <FormRow label="Date of Birth *">
                    <input className="input-field" type="date" required value={form.date_of_birth} onChange={e => setForm(f => ({ ...f, date_of_birth: e.target.value }))} />
                  </FormRow>
                  <FormRow label="Passport Expiry *">
                    <input className="input-field" type="date" required value={form.passport_expiry} onChange={e => setForm(f => ({ ...f, passport_expiry: e.target.value }))} />
                  </FormRow>
                </div>
                <FormRow label="Email *">
                  <input className="input-field" type="email" required value={form.email} onChange={e => setForm(f => ({ ...f, email: e.target.value }))} placeholder="applicant@email.com" />
                </FormRow>
                <FormRow label="Phone *">
                  <input className="input-field" required value={form.phone} onChange={e => setForm(f => ({ ...f, phone: e.target.value }))} placeholder="+244923456789" />
                </FormRow>
                <FormRow label="Priority">
                  <select className="input-field" value={form.priority} onChange={e => setForm(f => ({ ...f, priority: e.target.value }))}>
                    <option value="normal">Normal</option>
                    <option value="high">High</option>
                  </select>
                </FormRow>
              </div>
              <div style={{ display: 'flex', gap: 10, marginTop: 24 }}>
                <button type="button" className="btn-ghost" style={{ flex: 1, justifyContent: 'center' }} onClick={() => setShowModal(false)}>
                  Cancel
                </button>
                <button type="submit" className="btn-primary" style={{ flex: 1, justifyContent: 'center' }} disabled={saving}>
                  {saving ? '⏳ Saving…' : '✅ Save Profile'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Confirm Delete */}
      {deleteId && (
        <div className="modal-overlay" onClick={() => setDeleteId(null)}>
          <div className="modal-box" style={{ maxWidth: 400 }} onClick={e => e.stopPropagation()}>
            <div style={{ textAlign: 'center', marginBottom: 24 }}>
              <div style={{ fontSize: 48, marginBottom: 12 }}>🗑️</div>
              <h3 style={{ fontWeight: 700, fontSize: 18, color: '#f1f5f9', marginBottom: 8 }}>Delete Profile?</h3>
              <p style={{ color: '#94a3b8', fontSize: 14 }}>This action cannot be undone.</p>
            </div>
            <div style={{ display: 'flex', gap: 10 }}>
              <button className="btn-ghost" style={{ flex: 1, justifyContent: 'center' }} onClick={() => setDeleteId(null)}>Cancel</button>
              <button className="btn-danger" style={{ flex: 1, justifyContent: 'center' }} onClick={() => handleDelete(deleteId)}>Delete</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

function FormRow({ label, children }) {
  return (
    <div>
      <label style={{ fontSize: 12, fontWeight: 600, color: '#64748b', textTransform: 'uppercase', letterSpacing: '0.5px', display: 'block', marginBottom: 6 }}>
        {label}
      </label>
      {children}
    </div>
  );
}
