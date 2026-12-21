export function SectionRail({ items, activeId }) {
  return (
    <aside className="section-rail" aria-label="Section progress">
      {items.map((item) => (
        <a
          key={item.id}
          href={`#${item.id}`}
          className={`section-rail__item ${activeId === item.id ? 'is-active' : ''}`}
          aria-label={`Jump to ${item.label}`}
          aria-current={activeId === item.id ? 'true' : undefined}
        >
          <span className="section-rail__label">{item.label}</span>
          <span className="section-rail__dot" />
        </a>
      ))}
    </aside>
  );
}
