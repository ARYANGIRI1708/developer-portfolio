export function Education({ education }) {
  return (
    <section id="education" className="section">
      <div className="container">
        <div className="section-header reveal">
          <span className="eyebrow">02 · Education</span>
          <h2 className="section-title">Academic Background</h2>
          <p className="section-subtitle">
            Undergraduate coursework in Computer Science &amp; Engineering (AI &amp; ML) and secondary academic record.
          </p>
        </div>

        <div className="education-list reveal">
          {(education || []).map((item) => (
            <article key={item.id} className="timeline-item">
              <div className="timeline-item__top">
                <h3 className="timeline-item__role">{item.degree}</h3>
                <span className="timeline-item__period">{item.period}</span>
              </div>
              <p className="timeline-item__org">{item.institution}</p>
              {item.meta && <p className="timeline-item__meta">{item.meta}</p>}
            </article>
          ))}
        </div>
      </div>
    </section>
  );
}
