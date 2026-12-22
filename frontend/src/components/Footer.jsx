export function Footer({ profile }) {
  const year = new Date().getFullYear();

  return (
    <footer className="site-footer">
      <div className="container site-footer__inner">
        <div className="site-footer__brand">
          <span aria-hidden="true">{profile.monogram}</span>
          <span>© {year} {profile.name}</span>
        </div>

        <p>{profile.role} · {profile.location}</p>

        <div className="site-footer__links">
          <a href="#home">Back to top</a>
          <a href="#admin">Admin</a>
        </div>
      </div>
    </footer>
  );
}
