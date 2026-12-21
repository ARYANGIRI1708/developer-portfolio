import { useEffect, useState } from 'react';
import {
  adminLogin,
  fetchAdminMessages,
  fetchHealth,
  uploadAdminResume,
} from '../lib/api';

const TOKEN_KEY = 'portfolio-admin-token';

export function AdminPanel({ onResumeUpdated }) {
  const [token, setToken] = useState(() => sessionStorage.getItem(TOKEN_KEY) || '');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [authError, setAuthError] = useState('');
  const [authLoading, setAuthLoading] = useState(false);

  const [health, setHealth] = useState(null);
  const [messages, setMessages] = useState([]);
  const [messagesLoading, setMessagesLoading] = useState(false);
  const [messagesError, setMessagesError] = useState('');
  const [uploadStatus, setUploadStatus] = useState(null);
  const [uploading, setUploading] = useState(false);

  useEffect(() => {
    fetchHealth()
      .then(setHealth)
      .catch(() => setHealth({ status: 'offline' }));
  }, []);

  useEffect(() => {
    if (!token) return;
    let active = true;
    setMessagesLoading(true);
    setMessagesError('');

    fetchAdminMessages(token)
      .then((res) => {
        if (active) setMessages(res?.messages || []);
      })
      .catch((err) => {
        if (!active) return;
        if (err.status === 401 || err.status === 403) {
          sessionStorage.removeItem(TOKEN_KEY);
          setToken('');
          setAuthError(err.message || 'Session expired. Please sign in again.');
        } else {
          setMessagesError(err.message || 'Unable to load contact messages right now.');
        }
      })
      .finally(() => {
        if (active) setMessagesLoading(false);
      });

    return () => {
      active = false;
    };
  }, [token]);

  const handleLogin = async (event) => {
    event.preventDefault();
    setAuthLoading(true);
    setAuthError('');
    try {
      const data = await adminLogin(email.trim(), password);
      sessionStorage.setItem(TOKEN_KEY, data.access_token);
      setToken(data.access_token);
      setPassword('');
    } catch (err) {
      setAuthError(err.message || 'Sign-in failed. Verify Supabase Auth configuration.');
    } finally {
      setAuthLoading(false);
    }
  };

  const handleLogout = () => {
    sessionStorage.removeItem(TOKEN_KEY);
    setToken('');
    setMessages([]);
    setMessagesError('');
    setUploadStatus(null);
  };

  const handleResumeUpload = async (event) => {
    const file = event.target.files?.[0];
    if (!file) return;
    setUploading(true);
    setUploadStatus(null);
    try {
      const result = await uploadAdminResume(token, file);
      setUploadStatus({
        type: 'success',
        text: 'Resume uploaded successfully to Supabase Storage.',
        url: result?.resume_url || '',
      });
      if (result?.resume_url && onResumeUpdated) {
        onResumeUpdated(result.resume_url);
      }
    } catch (err) {
      if (err.status === 401 || err.status === 403) {
        sessionStorage.removeItem(TOKEN_KEY);
        setToken('');
        setAuthError(err.message || 'Session expired. Please sign in again.');
      } else {
        setUploadStatus({ type: 'error', text: err.message });
      }
    } finally {
      setUploading(false);
      event.target.value = '';
    }
  };

  const services = health?.services;

  return (
    <main className="admin-shell">
      <div className="container">
        <div className="section-header">
          <span className="eyebrow">Admin Console</span>
          <h1 className="section-title">Portfolio Management</h1>
          <p className="section-subtitle">
            Protected via Supabase Auth JWT verification. Review contact messages stored in PostgreSQL and manage your resume PDF in Supabase Storage.
          </p>
        </div>

        {!token ? (
          <div className="surface-card admin-card">
            <h2 className="font-display" style={{ fontSize: '1.45rem', marginBottom: '0.35rem' }}>
              Sign in
            </h2>
            <p className="form-hint" style={{ marginBottom: '1.5rem' }}>
              Use your Supabase Auth owner account credentials.
            </p>

            <form className="contact-form" onSubmit={handleLogin}>
              <div className="form-group">
                <label htmlFor="admin-email" className="form-label">
                  Email
                </label>
                <input
                  id="admin-email"
                  type="email"
                  required
                  className="form-input"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                />
              </div>

              <div className="form-group">
                <label htmlFor="admin-password" className="form-label">
                  Password
                </label>
                <input
                  id="admin-password"
                  type="password"
                  required
                  className="form-input"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                />
              </div>

              {authError && (
                <div className="form-feedback form-feedback--error" role="alert">
                  {authError}
                </div>
              )}

              <button type="submit" className="btn btn-primary" disabled={authLoading}>
                {authLoading ? 'Signing in...' : 'Sign in'}
              </button>
            </form>

            {health && (
              <div style={{ marginTop: '1.5rem', paddingTop: '1rem', borderTop: '1px solid var(--border-subtle)' }}>
                <p className="form-hint">
                  API: <strong>{health.status}</strong>
                  {services
                    ? ` · DB: ${services.supabase ? 'ready' : 'not configured'} · Auth: ${services.supabase_auth ? 'ready' : 'not configured'} · Storage: ${services.supabase_storage ? 'ready' : 'not configured'}`
                    : ''}
                </p>
              </div>
            )}
          </div>
        ) : (
          <>
            <div style={{ display: 'flex', justifyContent: 'flex-end', marginBottom: '1.25rem' }}>
              <button type="button" className="btn btn-secondary btn-sm" onClick={handleLogout}>
                Sign out
              </button>
            </div>

            <div className="admin-dashboard">
              <div className="surface-card admin-panel-box">
                <div>
                  <h2 className="font-display" style={{ fontSize: '1.3rem' }}>
                    Resume Asset (Supabase Storage)
                  </h2>
                  <p className="form-hint" style={{ marginTop: '0.25rem' }}>
                    Upload a PDF file (max 5 MB) to replace the public resume download link.
                  </p>
                </div>

                <input
                  type="file"
                  accept="application/pdf"
                  disabled={uploading}
                  onChange={handleResumeUpload}
                  aria-label="Upload resume PDF"
                />

                {uploading && <p className="form-hint">Uploading resume PDF...</p>}

                {uploadStatus && (
                  <div className={`form-feedback form-feedback--${uploadStatus.type}`}>
                    <span>
                      {uploadStatus.text}
                      {uploadStatus.url && (
                        <>
                          {' '}
                          <a href={uploadStatus.url} className="text-link" target="_blank" rel="noreferrer">
                            View PDF
                          </a>
                        </>
                      )}
                    </span>
                  </div>
                )}
              </div>

              <div className="surface-card admin-panel-box">
                <div>
                  <h2 className="font-display" style={{ fontSize: '1.3rem' }}>
                    Contact Inbox ({messages.length})
                  </h2>
                  <p className="form-hint" style={{ marginTop: '0.25rem' }}>
                    Recent inquiries stored in Supabase PostgreSQL.
                  </p>
                </div>

                {messagesError && (
                  <div className="form-feedback form-feedback--error" role="alert">
                    {messagesError}
                  </div>
                )}

                {messagesLoading ? (
                  <p className="form-hint">Loading messages...</p>
                ) : messages.length === 0 && !messagesError ? (
                  <p className="form-hint">No messages yet.</p>
                ) : (
                  <div className="admin-message-list">
                    {messages.map((msg) => (
                      <div key={msg.id} className="admin-message-item">
                        <div style={{ display: 'flex', justifyContent: 'space-between', gap: '0.5rem' }}>
                          <strong style={{ fontSize: '0.875rem' }}>{msg.subject}</strong>
                          <span className="font-mono" style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>
                            {msg.created_at ? msg.created_at.slice(0, 10) : ''}
                          </span>
                        </div>
                        <span style={{ fontSize: '0.78rem', color: 'var(--accent-text)' }}>
                          {msg.name} · {msg.email}
                        </span>
                        <p style={{ fontSize: '0.82rem', color: 'var(--text-secondary)', marginTop: '0.25rem' }}>
                          {msg.message}
                        </p>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </>
        )}
      </div>
    </main>
  );
}
