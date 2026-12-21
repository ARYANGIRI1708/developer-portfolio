export function Skills({ skills, currentlyLearning }) {
  return (
    <section id="skills" className="section">
      <div className="container">
        <div className="section-header reveal">
          <span className="eyebrow">03 · Skills</span>
          <h2 className="section-title">Skills &amp; Tools</h2>
          <p className="section-subtitle">
            Programming languages, computer science fundamentals, backend basics, and tools I work with regularly.
          </p>
        </div>

        <div className="skills-matrix reveal">
          {(skills || []).map((row) => (
            <div key={row.group} className="skill-row">
              <div className="skill-row__group">
                <h3 className="skill-row__title">{row.group}</h3>
                {row.description && <p className="skill-row__desc">{row.description}</p>}
              </div>

              <ul className="skill-row__items" aria-label={row.group}>
                {(row.items || []).map((item) => (
                  <li key={item} className="skill-chip">
                    {item}
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>

        {currentlyLearning?.length > 0 && (
          <div className="skills-learning reveal">
            <span className="skills-learning__label">Currently deepening</span>
            <div className="skill-row__items">
              {currentlyLearning.map((item) => (
                <span key={item} className="tag">
                  {item}
                </span>
              ))}
            </div>
          </div>
        )}
      </div>
    </section>
  );
}
