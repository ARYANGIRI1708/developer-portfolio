import { IconCode, IconLaptop } from './Icons';

export function Skills({ skills, currentlyLearning }) {
  return (
    <section id="skills" className="section section--alt">
      <div className="container">
        <div className="section-header reveal">
          <span className="eyebrow">Skills</span>
          <h2 className="section-title">Skills &amp; Tools</h2>
          <p className="section-subtitle">
            Programming languages, computer science fundamentals, backend basics, and tools I work with regularly.
          </p>
        </div>

        <div className="skills-grid reveal">
          {(skills || []).map((row, idx) => (
            <article key={row.group} className="surface-card skill-card">
              <div className="skill-card__header">
                <span className="icon-circle icon-circle--sm" aria-hidden="true">
                  {idx % 2 === 0 ? <IconCode size={16} /> : <IconLaptop size={16} />}
                </span>
                <div>
                  <h3 className="skill-card__title">{row.group}</h3>
                  {row.description && <p className="skill-card__desc">{row.description}</p>}
                </div>
              </div>

              <ul className="skill-row__items" aria-label={row.group}>
                {(row.items || []).map((item) => (
                  <li key={item} className="skill-chip">
                    {item}
                  </li>
                ))}
              </ul>
            </article>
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
