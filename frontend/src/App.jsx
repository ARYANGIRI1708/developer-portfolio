import { useEffect, useMemo, useState } from 'react';
import { DEFAULT_PORTFOLIO } from './data/portfolio';
import { fetchPortfolio } from './lib/api';
import { useRevealObserver, useScrollSpy } from './hooks/useScrollSpy';
import { useTheme } from './hooks/useTheme';
import { Navbar } from './components/Navbar';
import { SectionRail } from './components/SectionRail';
import { Hero } from './components/Hero';
import { About } from './components/About';
import { Education } from './components/Education';
import { Skills } from './components/Skills';
import { Credentials } from './components/Credentials';
import { Contact } from './components/Contact';
import { AdminPanel } from './components/AdminPanel';
import { Footer } from './components/Footer';

const NAV_ITEMS = [
  { id: 'home', label: 'Overview' },
  { id: 'about', label: 'About' },
  { id: 'education', label: 'Education' },
  { id: 'skills', label: 'Skills' },
  { id: 'credentials', label: 'Certifications' },
  { id: 'contact', label: 'Contact' },
];

export default function App() {
  const { theme, toggleTheme } = useTheme();
  const [portfolio, setPortfolio] = useState(DEFAULT_PORTFOLIO);
  const [isAdminView, setIsAdminView] = useState(() => window.location.hash === '#admin');

  const sectionIds = useMemo(() => NAV_ITEMS.map((item) => item.id), []);
  const { activeId, progress, isScrolled } = useScrollSpy(sectionIds);

  useRevealObserver(isAdminView ? 'admin' : 'portfolio');

  useEffect(() => {
    const onHashChange = () => {
      const admin = window.location.hash === '#admin';
      setIsAdminView(admin);
      if (admin) window.scrollTo({ top: 0, behavior: 'auto' });
    };
    window.addEventListener('hashchange', onHashChange);
    return () => window.removeEventListener('hashchange', onHashChange);
  }, []);

  // Hydrate live portfolio data from FastAPI (falls back silently to DEFAULT_PORTFOLIO)
  useEffect(() => {
    let active = true;
    fetchPortfolio()
      .then((data) => {
        if (active && data?.profile) {
          setPortfolio(data);
        }
      })
      .catch(() => {
        // Static fallback already rendered; no blocking error UI needed
      });
    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    const name = portfolio.profile?.name || 'Developer Portfolio';
    document.title = isAdminView
      ? `Admin | ${name}`
      : `${name} — ${portfolio.profile?.role || 'Aspiring AI/ML Engineer'}`;
  }, [isAdminView, portfolio.profile]);

  const handleResumeUpdated = (newUrl) => {
    setPortfolio((prev) => ({
      ...prev,
      profile: { ...prev.profile, resumeUrl: newUrl },
    }));
  };

  return (
    <>
      <a href="#main-content" className="skip-link">
        Skip to main content
      </a>

      {!isAdminView && (
        <div className="scroll-progress" aria-hidden="true">
          <div
            className="scroll-progress__bar"
            style={{ transform: `scaleX(${progress})` }}
          />
        </div>
      )}

      <Navbar
        profile={portfolio.profile}
        navItems={NAV_ITEMS.filter((item) => item.id !== 'home')}
        activeId={activeId}
        isScrolled={isScrolled}
        theme={theme}
        onToggleTheme={toggleTheme}
        isAdminView={isAdminView}
      />

      {!isAdminView && <SectionRail items={NAV_ITEMS} activeId={activeId} />}

      {isAdminView ? (
        <AdminPanel onResumeUpdated={handleResumeUpdated} />
      ) : (
        <main id="main-content">
          <Hero profile={portfolio.profile} />
          <About about={portfolio.about} />
          <Education education={portfolio.education} />
          <Skills
            skills={portfolio.skills}
            currentlyLearning={portfolio.currentlyLearning}
          />
          <Credentials credentials={portfolio.credentials} />
          <Contact profile={portfolio.profile} />
        </main>
      )}

      <Footer profile={portfolio.profile} />
    </>
  );
}
