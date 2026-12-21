export function Footer({ profile }) {
  const year = new Date().getFullYear();

  return (
    <footer className="site-footer">
      <div className="container site-footer__inner">
        <p>
          © {year} {profile.name}. Built with React, Vite, FastAPI &amp; Supabase.
        </p>

        <div className="site-footer__links">
          <a href="#home">Back to top</a>
          <a href="#admin">Admin</a>
        </div>
      </div>
    </footer>
  );
}
