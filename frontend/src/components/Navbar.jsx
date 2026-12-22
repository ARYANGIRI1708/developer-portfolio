import { useEffect, useState } from 'react';
import { IconClose, IconDownload, IconMenu, IconMoon, IconSun } from './Icons';

export function Navbar({ profile, navItems, activeId, isScrolled, theme, onToggleTheme, isAdminView }) {
  const [menuOpen, setMenuOpen] = useState(false);

  useEffect(() => {
    const onResize = () => {
      if (window.innerWidth >= 900) setMenuOpen(false);
    };
    window.addEventListener('resize', onResize);
    return () => window.removeEventListener('resize', onResize);
  }, []);

  useEffect(() => {
    document.body.style.overflow = menuOpen ? 'hidden' : '';
    return () => {
      document.body.style.overflow = '';
    };
  }, [menuOpen]);

  const resumeHref = profile.resumeUrl || '#contact';
  const resumeExternal = Boolean(profile.resumeUrl);

  return (
    <>
      <header className={`site-header ${isScrolled ? 'is-scrolled' : ''}`}>
        <div className="container site-header__inner">
          <a
            href="#home"
            className="brand"
            onClick={() => setMenuOpen(false)}
          >
            <span className="brand__monogram" aria-hidden="true">
              {profile.monogram}
            </span>
            <span>{profile.name}</span>
          </a>

          {!isAdminView && (
            <nav className="nav-links" aria-label="Primary navigation">
              {navItems.map((item) => (
                <a
                  key={item.id}
                  href={`#${item.id}`}
                  className={`nav-link ${activeId === item.id ? 'is-active' : ''}`}
                >
                  {item.label}
                </a>
              ))}
            </nav>
          )}

          <div className="nav-actions">
            {isAdminView && (
              <a href="#home" className="nav-back-btn">
                Back to portfolio
              </a>
            )}

            <button
              type="button"
              className="theme-switch"
              onClick={onToggleTheme}
              role="switch"
              aria-checked={theme === 'dark'}
              aria-label={theme === 'light' ? 'Switch to dark theme' : 'Switch to light theme'}
              title={theme === 'light' ? 'Dark mode' : 'Light mode'}
            >
              <span className="theme-switch__thumb" aria-hidden="true" />
              <span className="theme-switch__icon theme-switch__icon--sun">
                <IconSun size={13} />
              </span>
              <span className="theme-switch__icon theme-switch__icon--moon">
                <IconMoon size={13} />
              </span>
            </button>

            {!isAdminView && (
              <button
                type="button"
                className="nav-toggle"
                onClick={() => setMenuOpen((open) => !open)}
                aria-expanded={menuOpen}
                aria-controls="mobile-navigation"
                aria-label={menuOpen ? 'Close navigation menu' : 'Open navigation menu'}
              >
                {menuOpen ? <IconClose size={18} /> : <IconMenu size={18} />}
              </button>
            )}
          </div>
        </div>
      </header>

      {menuOpen && !isAdminView && (
        <div id="mobile-navigation" className="mobile-nav" role="dialog" aria-label="Navigation menu">
          <ul className="mobile-nav__list">
            {navItems.map((item, idx) => (
              <li key={item.id}>
                <a
                  href={`#${item.id}`}
                  className="mobile-nav__link"
                  onClick={() => setMenuOpen(false)}
                >
                  <span>{item.label}</span>
                  <span className="mobile-nav__index">0{idx + 1}</span>
                </a>
              </li>
            ))}
          </ul>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
            <a
              href={resumeHref}
              className="btn btn-primary"
              onClick={() => setMenuOpen(false)}
              {...(resumeExternal ? { target: '_blank', rel: 'noreferrer' } : {})}
            >
              <IconDownload size={15} />
              <span>{resumeExternal ? 'Download Resume' : 'Request Resume'}</span>
            </a>
            <p style={{ textAlign: 'center', fontSize: '0.78rem', color: 'rgba(255,255,255,0.68)' }}>
              {profile.role} · {profile.location}
            </p>
          </div>
        </div>
      )}
    </>
  );
}
