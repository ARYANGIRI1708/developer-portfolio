function renderFormattedParagraph(text) {
  const parts = text.split(/(\*\*.*?\*\*)/g);
  return parts.map((part, index) => {
    if (part.startsWith('**') && part.endsWith('**')) {
      return <strong key={index}>{part.slice(2, -2)}</strong>;
    }
    return part;
  });
}

export function About({ about }) {
  return (
    <section id="about" className="section section--alt">
      <div className="container">
        <div className="section-header reveal">
          <span className="eyebrow">About Me</span>
          <h2 className="section-title">Building strong fundamentals in AI, ML, and software.</h2>
        </div>

        <div className="about-grid">
          <div className="surface-card about-prose-card reveal">
            {(about.paragraphs || []).map((paragraph, idx) => (
              <p key={idx}>{renderFormattedParagraph(paragraph)}</p>
            ))}
          </div>

          <div className="surface-card facts-card reveal" style={{ '--reveal-delay': '80ms' }}>
            <dl className="facts-list">
              {(about.facts || []).map((fact) => (
                <div key={fact.key} className="facts-list__row">
                  <dt className="facts-list__key">{fact.key}</dt>
                  <dd className="facts-list__val">{fact.value}</dd>
                </div>
              ))}
            </dl>
          </div>
        </div>

        <div className="principles-grid reveal">
          {(about.principles || []).map((item) => (
            <article key={item.num} className="surface-card principle-card">
              <div className="principle-card__header">
                <span className="icon-circle icon-circle--sm principle-card__num" aria-hidden="true">
                  {item.num}
                </span>
                <h3 className="principle-card__title">{item.title}</h3>
              </div>
              <p className="principle-card__body">{item.body}</p>
            </article>
          ))}
        </div>
      </div>
    </section>
  );
}
