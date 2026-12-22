import { useState } from 'react';
import { submitContact } from '../lib/api';
import { IconArrowRight, IconArrowUpRight, IconCheck, IconCopy } from './Icons';

const INITIAL_FORM = {
  name: '',
  email: '',
  subject: '',
  message: '',
};

export function Contact({ profile }) {
  const [form, setForm] = useState(INITIAL_FORM);
  const [submitting, setSubmitting] = useState(false);
  const [feedback, setFeedback] = useState(null);
  const [copied, setCopied] = useState(false);

  const handleCopyEmail = async () => {
    try {
      await navigator.clipboard.writeText(profile.email);
      setCopied(true);
      setTimeout(() => setCopied(false), 2400);
    } catch {
      setCopied(false);
    }
  };

  const handleChange = (event) => {
    const { name, value } = event.target;
    setForm((prev) => ({ ...prev, [name]: value }));
    if (feedback) setFeedback(null);
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    if (form.message.trim().length < 10) {
      setFeedback({
        type: 'error',
        text: 'Please write a brief message of at least 10 characters.',
      });
      return;
    }

    setSubmitting(true);
    setFeedback(null);

    try {
      const result = await submitContact({
        name: form.name.trim(),
        email: form.email.trim(),
        subject: form.subject.trim(),
        message: form.message.trim(),
      });
      setForm(INITIAL_FORM);
      setFeedback({
        type: 'success',
        text: result?.message || 'Thank you — your message has been received.',
      });
    } catch (error) {
      setFeedback({
        type: 'error',
        text:
          error.message === 'Failed to fetch'
            ? `Unable to reach the API server right now. You can email me directly at ${profile.email}.`
            : error.message,
      });
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <section id="contact" className="section section--alt">
      <div className="container">
        <div className="section-header reveal">
          <span className="eyebrow">Contact</span>
          <h2 className="section-title">Start a conversation.</h2>
          <p className="section-subtitle">
            Interested in connecting about AI/ML, programming, hackathons, or student opportunities? Send a note below or reach out directly.
          </p>
        </div>

        <div className="contact-grid">
          <div className="contact-info reveal">
            <div className="surface-card contact-email-box">
              <div>
                <p className="form-hint" style={{ marginBottom: '0.2rem' }}>
                  Direct email
                </p>
                <span className="contact-email-box__address">{profile.email}</span>
              </div>
              <button
                type="button"
                className="btn btn-secondary btn-sm"
                onClick={handleCopyEmail}
              >
                {copied ? <IconCheck size={14} /> : <IconCopy size={14} />}
                <span>{copied ? 'Copied' : 'Copy'}</span>
              </button>
            </div>

            <div className="surface-card contact-links-card">
              <div className="contact-links-list">
                {profile.githubUrl && (
                  <a href={profile.githubUrl} target="_blank" rel="noreferrer">
                    <span>GitHub</span>
                    <IconArrowUpRight size={15} />
                  </a>
                )}
                {profile.linkedinUrl && (
                  <a href={profile.linkedinUrl} target="_blank" rel="noreferrer">
                    <span>LinkedIn</span>
                    <IconArrowUpRight size={15} />
                  </a>
                )}
                {profile.resumeUrl && (
                  <a href={profile.resumeUrl} target="_blank" rel="noreferrer">
                    <span>Download Resume (PDF)</span>
                    <IconArrowUpRight size={15} />
                  </a>
                )}
                <a href={`mailto:${profile.email}`}>
                  <span>Open email client</span>
                  <IconArrowUpRight size={15} />
                </a>
              </div>
            </div>
          </div>

          <div className="surface-card contact-form-card reveal" style={{ '--reveal-delay': '80ms' }}>
            <form className="contact-form" onSubmit={handleSubmit} noValidate>
              <div className="contact-form__row">
                <div className="form-group">
                  <label htmlFor="contact-name" className="form-label">
                    Name
                  </label>
                  <input
                    id="contact-name"
                    name="name"
                    type="text"
                    required
                    minLength={2}
                    placeholder="Alex Morgan"
                    className="form-input"
                    value={form.name}
                    onChange={handleChange}
                  />
                </div>

                <div className="form-group">
                  <label htmlFor="contact-email" className="form-label">
                    Email
                  </label>
                  <input
                    id="contact-email"
                    name="email"
                    type="email"
                    required
                    placeholder="alex@company.com"
                    className="form-input"
                    value={form.email}
                    onChange={handleChange}
                  />
                </div>
              </div>

              <div className="form-group">
                <label htmlFor="contact-subject" className="form-label">
                  Subject
                </label>
                <input
                  id="contact-subject"
                  name="subject"
                  type="text"
                  required
                  minLength={3}
                  placeholder="Software Engineer role / Project inquiry"
                  className="form-input"
                  value={form.subject}
                  onChange={handleChange}
                />
              </div>

              <div className="form-group">
                <label htmlFor="contact-message" className="form-label">
                  Message
                </label>
                <textarea
                  id="contact-message"
                  name="message"
                  required
                  minLength={10}
                  placeholder="Share a bit about the team, role, or timeline..."
                  className="form-textarea"
                  value={form.message}
                  onChange={handleChange}
                />
                <span className="form-hint">
                  Messages are persisted via FastAPI &amp; PostgreSQL and forwarded via Resend.
                </span>
              </div>

              {feedback && (
                <div
                  className={`form-feedback form-feedback--${feedback.type}`}
                  role={feedback.type === 'error' ? 'alert' : 'status'}
                >
                  <span>{feedback.text}</span>
                </div>
              )}

              <div>
                <button type="submit" className="btn btn-primary" disabled={submitting}>
                  <span>{submitting ? 'Sending...' : 'Send message'}</span>
                  <IconArrowRight size={14} />
                </button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </section>
  );
}
