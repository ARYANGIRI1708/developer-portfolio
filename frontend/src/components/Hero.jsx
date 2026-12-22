import {
  IconArrowRight,
  IconAward,
  IconCode,
  IconDownload,
  IconGitHub,
  IconGraduation,
  IconLaptop,
  IconLinkedIn,
  IconMail,
} from './Icons';

function HeroGeometry() {
  return (
    <svg
      className="hero-art__svg"
      viewBox="0 0 420 420"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
    >
      {/* Diagonal navy & accent-blue stripes matching reference */}
      <path d="M295 30 L410 145 L380 175 L265 60 Z" fill="var(--hero-stripe-primary)" />
      <path d="M335 12 L420 97 L402 115 L317 30 Z" fill="var(--hero-stripe-secondary)" opacity="0.65" />
      <path d="M128 318 L184 374" stroke="var(--hero-stripe-primary)" strokeWidth="14" strokeLinecap="round" opacity="0.85" />

      {/* Main soft blue circle backdrop */}
      <circle cx="218" cy="222" r="144" fill="var(--hero-blob-fill)" />

      {/* Subtle dot grid accent */}
      <g fill="var(--hero-dot-color)" opacity="0.48">
        {[0, 1, 2, 3, 4].map((row) =>
          [0, 1, 2, 3, 4].map((col) => (
            <circle key={`${row}-${col}`} cx={44 + col * 14} cy={58 + row * 14} r="2.6" />
          )),
        )}
      </g>
    </svg>
  );
}

export function Hero({ profile }) {
  const resumeHref = profile.resumeUrl || '#contact';
  const resumeExternal = Boolean(profile.resumeUrl);

  const quickCards = [
    {
      href: '#education',
      title: 'Education',
      desc: 'B.Tech CSE (AI & ML) · Bansal Institute · CGPA 8.3',
      icon: <IconGraduation size={20} />,
    },
    {
      href: '#skills',
      title: 'Skills',
      desc: 'C++, Python, DSA, OOP, FastAPI & developer tools',
      icon: <IconLaptop size={20} />,
    },
    {
      href: '#credentials',
      title: 'Certifications',
      desc: 'CS50P, AR Workshop, Saylor & hackathons',
      icon: <IconAward size={20} />,
    },
  ];

  return (
    <section id="home" className="hero">
      <div className="container">
        <div className="hero__grid">
          <div className="reveal is-visible">
            <div className="hero__role-pill">
              <IconCode size={14} />
              <span>{profile.role}</span>
            </div>

            <h1 className="hero__title">
              Hi, I&apos;m <span className="hero__title-accent">{profile.name}</span>
              <span className="hero__title-sub">B.Tech CSE (AI &amp; ML)</span>
            </h1>

            <p className="hero__lead">{profile.summary}</p>

            <div className="hero__actions">
              <a
                href={resumeHref}
                className="btn btn-primary"
                {...(resumeExternal ? { target: '_blank', rel: 'noreferrer' } : {})}
              >
                <IconDownload size={15} />
                <span>{resumeExternal ? 'Download Resume' : 'Request Resume'}</span>
              </a>
              <a href="#contact" className="btn btn-secondary">
                <IconMail size={15} />
                <span>Contact Me</span>
              </a>
            </div>

            <div className="hero__socials" aria-label="External profiles">
              {profile.githubUrl && (
                <a
                  href={profile.githubUrl}
                  className="social-link"
                  target="_blank"
                  rel="noreferrer"
                  aria-label="GitHub profile"
                  title="GitHub"
                >
                  <IconGitHub size={21} />
                </a>
              )}
              {profile.linkedinUrl && (
                <a
                  href={profile.linkedinUrl}
                  className="social-link"
                  target="_blank"
                  rel="noreferrer"
                  aria-label="LinkedIn profile"
                  title="LinkedIn"
                >
                  <IconLinkedIn size={20} />
                </a>
              )}
              <a
                href={`mailto:${profile.email}`}
                className="social-link"
                aria-label="Send email"
                title={profile.email}
              >
                <IconMail size={20} />
              </a>
            </div>
          </div>

          <div className="hero__visual reveal is-visible">
            <div className="hero-art">
              <HeroGeometry />
              <div className="hero-art__plate">
                {profile.avatarUrl ? (
                  <img
                    src={profile.avatarUrl}
                    alt={`Portrait of ${profile.name}`}
                    className="hero-art__img"
                  />
                ) : (
                  <>
                    <span className="hero-art__monogram" aria-hidden="true">
                      {profile.monogram}
                    </span>
                    <span className="hero-art__label">2025 — 2029</span>
                    <span className="hero-art__sub">Bhopal, India</span>
                  </>
                )}
              </div>
            </div>
          </div>
        </div>

        <div className="hero-cards reveal is-visible">
          {quickCards.map((card) => (
            <a key={card.title} href={card.href} className="surface-card hero-card">
              <span className="icon-circle" aria-hidden="true">
                {card.icon}
              </span>
              <div className="hero-card__content">
                <h2 className="hero-card__title">{card.title}</h2>
                <p className="hero-card__desc">{card.desc}</p>
              </div>
              <span className="arrow-circle hero-card__action" aria-hidden="true">
                <IconArrowRight size={14} />
              </span>
            </a>
          ))}
        </div>
      </div>
    </section>
  );
}
