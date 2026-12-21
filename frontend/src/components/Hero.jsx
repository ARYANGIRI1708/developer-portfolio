import { IconArrowRight, IconArrowUpRight, IconDownload } from './Icons';

export function Hero({ profile }) {
  const resumeHref = profile.resumeUrl || '#contact';
  const resumeExternal = Boolean(profile.resumeUrl);

  return (
    <section id="home" className="hero">
      <div className="container">
        <div className="hero__grid">
          <div className="reveal is-visible">
            <div className="hero__status">
              <span className="hero__status-dot" aria-hidden="true" />
              <span>{profile.availability}</span>
            </div>

            <h1 className="hero__title">
              {profile.headline}
              <em>{profile.headlineAccent}</em>
            </h1>

            <p className="hero__lead">
              <strong>{profile.name}</strong> — {profile.role}. {profile.summary}
            </p>

            <div className="hero__actions">
              <a href="#skills" className="btn btn-primary">
                <span>View technical skills</span>
                <IconArrowRight size={15} />
              </a>
              <a
                href={resumeHref}
                className="btn btn-secondary"
                {...(resumeExternal ? { target: '_blank', rel: 'noreferrer' } : {})}
              >
                <IconDownload size={15} />
                <span>{resumeExternal ? 'Download Resume' : 'Resume on request'}</span>
              </a>
              <a href="#contact" className="btn btn-ghost">
                Get in touch
              </a>
            </div>

            <div className="hero__socials" aria-label="External profiles">
              {profile.githubUrl && (
                <a href={profile.githubUrl} className="text-link" target="_blank" rel="noreferrer">
                  GitHub <IconArrowUpRight size={13} />
                </a>
              )}
              {profile.linkedinUrl && (
                <a href={profile.linkedinUrl} className="text-link" target="_blank" rel="noreferrer">
                  LinkedIn <IconArrowUpRight size={13} />
                </a>
              )}
              <a href={`mailto:${profile.email}`} className="text-link">
                Email <IconArrowUpRight size={13} />
              </a>
            </div>
          </div>

          <div className="hero__aside reveal is-visible">
            <div className="profile-frame">
              {profile.avatarUrl ? (
                <img
                  src={profile.avatarUrl}
                  alt={`Portrait of ${profile.name}`}
                  className="profile-frame__img"
                />
              ) : (
                <>
                  <div className="profile-frame__meta">
                    <span>Portfolio / 2026</span>
                    <span>{profile.location}</span>
                  </div>
                  <div className="profile-frame__monogram" aria-hidden="true">
                    {profile.monogram}
                  </div>
                  <p className="profile-frame__caption">
                    {profile.role} · {profile.availability}
                  </p>
                </>
              )}
            </div>
          </div>
        </div>

        <div className="hero__metrics reveal">
          {(profile.metrics || []).map((metric) => (
            <div key={metric.label} className="metric-item">
              <span className="metric-item__value">{metric.value}</span>
              <span className="metric-item__label">{metric.label}</span>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
