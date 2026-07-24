import { useState } from "react";
import { useFetch, api } from "../hooks/useFetch";
import { Link } from "react-router-dom";

export default function Companies() {
  const { data: companies, loading, error } = useFetch("/api/companies/");
  const [form, setForm] = useState({ name: "", siret: "", email: "" });
  const [submitting, setSubmitting] = useState(false);
  const [msg, setMsg] = useState(null);

  async function handleCreate(e) {
    e.preventDefault();
    setSubmitting(true);
    try {
      await api("POST", "/companies/", form);
      setMsg({ ok: true, text: "Entreprise créée" });
      setForm({ name: "", siret: "", email: "" });
      window.location.reload();
    } catch (err) {
      setMsg({ ok: false, text: err.message });
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div style={{ padding: 32 }}>
      <h1 style={{ fontSize: 24, fontWeight: 700, marginBottom: 24 }}>Entreprises</h1>

      {/* Create form */}
      <div style={{ background: "#fff", borderRadius: 12, padding: 24, marginBottom: 32, boxShadow: "0 1px 3px rgba(0,0,0,.08)" }}>
        <h2 style={{ fontSize: 16, fontWeight: 600, marginBottom: 16 }}>Nouvelle entreprise</h2>
        <form onSubmit={handleCreate} style={{ display: "flex", gap: 12, flexWrap: "wrap" }}>
          {[["Nom", "name"], ["SIRET", "siret"], ["Email RH", "email"]].map(([label, key]) => (
            <label key={key} style={{ display: "flex", flexDirection: "column", gap: 4, flex: "1 1 180px" }}>
              <span style={{ fontSize: 12, color: "#666" }}>{label}</span>
              <input
                value={form[key]} onChange={(e) => setForm({ ...form, [key]: e.target.value })}
                required style={{ padding: "8px 12px", border: "1px solid #ddd", borderRadius: 6, fontSize: 14 }}
              />
            </label>
          ))}
          <button type="submit" disabled={submitting} style={{ alignSelf: "flex-end", padding: "9px 20px", background: "#1a1a2e", color: "#fff", border: "none", borderRadius: 6, cursor: "pointer", fontWeight: 600 }}>
            {submitting ? "…" : "Créer"}
          </button>
        </form>
        {msg && <p style={{ marginTop: 12, color: msg.ok ? "#1a7f37" : "#c41c1c", fontSize: 13 }}>{msg.text}</p>}
      </div>

      {/* List */}
      {loading && <p>Chargement…</p>}
      {error && <p style={{ color: "red" }}>Erreur : {error.message}</p>}
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(280px, 1fr))", gap: 16 }}>
        {companies?.map((c) => (
          <Link key={c.id} to={`/companies/${c.id}`} style={{ textDecoration: "none" }}>
            <div style={{ background: "#fff", borderRadius: 12, padding: 20, boxShadow: "0 1px 3px rgba(0,0,0,.08)", transition: "box-shadow .15s" }}
              onMouseEnter={(e) => e.currentTarget.style.boxShadow = "0 4px 12px rgba(0,0,0,.12)"}
              onMouseLeave={(e) => e.currentTarget.style.boxShadow = "0 1px 3px rgba(0,0,0,.08)"}>
              <div style={{ fontWeight: 700, fontSize: 16, color: "#1a1a2e", marginBottom: 4 }}>{c.name}</div>
              <div style={{ color: "#999", fontSize: 12, marginBottom: 12 }}>SIRET {c.siret}</div>
              <div style={{ display: "flex", justifyContent: "space-between", fontSize: 13 }}>
                <span style={{ color: "#666" }}>{c.member_count} membre{c.member_count !== 1 ? "s" : ""}</span>
                <span style={{ color: "#1a56db" }}>{c.email}</span>
              </div>
            </div>
          </Link>
        ))}
      </div>
    </div>
  );
}
