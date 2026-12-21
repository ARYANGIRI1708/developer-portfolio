import { useMemo, useState } from 'react';
import { IconArrowUpRight } from './Icons';

export function Credentials({ credentials }) {
  const [filter, setFilter] = useState('All');

  const filters = useMemo(() => {
    const types = new Set((credentials || []).map((item) => item.type));
    return ['All', ...types];
  }, [credentials]);

  const items = useMemo(() => {
    if (filter === 'All') return credentials || [];
    return (credentials || []).filter((item) => item.type === filter);
  }, [credentials, filter]);

  return (
    <section id="credentials" className="section">
      <div className="container">
        <div className="section-header reveal">
          <span className="eyebrow">04 · Certifications &amp; Activities</span>
          <h2 className="section-title">Certifications &amp; Activities</h2>
          <p className="section-subtitle">
            Verified courses, technical certifications, campus involvement, and extracurricular activities.
          </p>
        </div>

        <div className="filter-bar reveal" role="group" aria-label="Filter certifications and activities">
          {filters.map((type) => (
            <button
              key={type}
              type="button"
              className="filter-pill"
              aria-pressed={filter === type}
              onClick={() => setFilter(type)}
            >
              {type}
            </button>
          ))}
        </div>

        <div className="credentials-grid reveal">
          {items.map((item) => (
            <article
              key={item.id}
              className="surface-card credential-card"
            >
              <div className="credential-card__top">
                <span className="credential-card__type">{item.type}</span>
                <span className="credential-card__year">{item.year}</span>
              </div>

              <h3 className="credential-card__title">{item.title}</h3>
              <p className="credential-card__issuer">{item.issuer}</p>

              {item.url && (
                <div className="credential-card__footer">
                  <a
                    href={item.url}
                    className="text-link"
                    style={{ fontSize: '0.78rem' }}
                    target="_blank"
                    rel="noreferrer"
                  >
                    View credential <IconArrowUpRight size={12} />
                  </a>
                </div>
              )}
            </article>
          ))}
        </div>
      </div>
    </section>
  );
}
