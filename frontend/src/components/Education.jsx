import { IconGraduation } from './Icons';

export function Education({ education }) {
  return (
    <section id="education" className="section">
      <div className="container">
        <div className="section-header reveal">
          <span className="eyebrow">Education</span>
          <h2 className="section-title">Academic Background</h2>
          <p className="section-subtitle">
            Undergraduate coursework in Computer Science &amp; Engineering (AI &amp; ML) and secondary academic record.
          </p>
        </div>

        <div className="education-list reveal">
          {(education || []).map((item) => (
            <article key={item.id} className="surface-card education-card">
              <div className="education-card__top">
                <span className="icon-circle icon-circle--sm" aria-hidden="true">
                  <IconGraduation size={17} />
                </span>
                <span className="education-card__period">{item.period}</span>
              </div>
              <h3 className="education-card__degree">{item.degree}</h3>
              <p className="education-card__org">{item.institution}</p>
              {item.meta && <p className="education-card__meta">{item.meta}</p>}
            </article>
          ))}
        </div>
      </div>
    </section>
  );
}
