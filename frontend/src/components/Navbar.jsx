import { NavLink } from "react-router-dom";

const s = {
  nav: { background: "#1a1a2e", padding: "0 24px", display: "flex", alignItems: "center", gap: 8, height: 56 },
  logo: { color: "#fff", fontWeight: 700, fontSize: 18, marginRight: 24, textDecoration: "none" },
  link: { color: "#aaa", textDecoration: "none", padding: "6px 14px", borderRadius: 6, fontSize: 14 },
  active: { color: "#fff", background: "rgba(255,255,255,0.1)" },
};

export default function Navbar() {
  return (
    <nav style={s.nav}>
      <a href="/" style={s.logo}>⚕ HIP</a>
      {[
        ["Dashboard", "/"],
        ["Entreprises", "/companies"],
        ["Factures", "/invoices"],
        ["Remboursements", "/claims"],
        ["Plans", "/plans"],
      ].map(([label, to]) => (
        <NavLink key={to} to={to} end={to === "/"} style={({ isActive }) => ({ ...s.link, ...(isActive ? s.active : {}) })}>
          {label}
        </NavLink>
      ))}
    </nav>
  );
}
