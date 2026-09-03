import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { useFetch, api } from "../hooks/useFetch";
import Badge from "../components/Badge";

export default function CompanyDetail() {
  const { id } = useParams();
  const { data: company, loading, error } = useFetch(`/api/companies/${id}`);
  const { data: members } = useFetch(`/api/companies/${id}/members`);
  const { data: invoices } = useFetch(`/api/companies/${id}/invoices`);
  const [form, setForm] = useState({ first_name: "", last_name: "", email: "", date_of_birth: "" });
  const [msg, setMsg] = useState(null);

  async function submitMember(e) {
    e.preventDefault();
    try {
      await api("POST", "/members/", { ...form, company_id: Number(id) });
      setMsg({ ok: true, text: "Salarié ajouté" });
      window.location.reload();
    } catch (err) {
      setMsg({ ok: false, text: err.message });
    }
  }

  if (loading) return <div style={{ padding: 32 }}>Chargement…</div>;
  if (error) return <div style={{ padding: 32, color: "red" }}>Erreur : {error.message}</div>;
  if (!company) return null;

  return (
    <div style={{ padding: 32 }}>
      <Link to="/companies" style={{ color: "#1a56db", fontSize: 13, textDecoration: "none" }}>← Entreprises</Link>
      <h1 style={{ fontSize: 24, fontWeight: 700, margin: "8px 0 4px" }}>{company.name}</h1>
      <div style={{ color: "#999", fontSize: 13, marginBottom: 24 }}>
        SIRET {company.siret} · {company.email} · {company.member_count} membre{company.member_count !== 1 ? "s" : ""}
      </div>

      <h2 style={{ fontSize: 16, fontWeight: 600, marginBottom: 12 }}>Membres</h2>

      <div style={{ background: "#fff", borderRadius: 12, padding: 24, marginBottom: 20, boxShadow: "0 1px 3px rgba(0,0,0,.08)" }}>
        <h3 style={{ fontSize: 14, fontWeight: 600, marginBottom: 16 }}>Ajouter un salarié</h3>
        <form onSubmit={submitMember} style={{ display: "flex", gap: 12, flexWrap: "wrap", alignItems: "flex-end" }}>
          <label style={{ display: "flex", flexDirection: "column", gap: 4, flex: "1 1 140px" }}>
            <span style={{ fontSize: 12, color: "#666" }}>Prénom</span>
            <input value={form.first_name} onChange={(e) => setForm({ ...form, first_name: e.target.value })} required
              style={{ padding: "8px 12px", border: "1px solid #ddd", borderRadius: 6, fontSize: 14 }} />
          </label>
          <label style={{ display: "flex", flexDirection: "column", gap: 4, flex: "1 1 140px" }}>
            <span style={{ fontSize: 12, color: "#666" }}>Nom</span>
            <input value={form.last_name} onChange={(e) => setForm({ ...form, last_name: e.target.value })} required
              style={{ padding: "8px 12px", border: "1px solid #ddd", borderRadius: 6, fontSize: 14 }} />
          </label>
          <label style={{ display: "flex", flexDirection: "column", gap: 4, flex: "1 1 200px" }}>
            <span style={{ fontSize: 12, color: "#666" }}>Email</span>
            <input type="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} required
              style={{ padding: "8px 12px", border: "1px solid #ddd", borderRadius: 6, fontSize: 14 }} />
          </label>
          <label style={{ display: "flex", flexDirection: "column", gap: 4, flex: "1 1 150px" }}>
            <span style={{ fontSize: 12, color: "#666" }}>Date de naissance</span>
            <input type="date" value={form.date_of_birth} onChange={(e) => setForm({ ...form, date_of_birth: e.target.value })}
              style={{ padding: "8px 12px", border: "1px solid #ddd", borderRadius: 6, fontSize: 14 }} />
          </label>
          <button type="submit" style={{ padding: "9px 20px", background: "#1a1a2e", color: "#fff", border: "none", borderRadius: 6, cursor: "pointer", fontWeight: 600 }}>
            Ajouter
          </button>
        </form>
        {msg && <p style={{ marginTop: 12, color: msg.ok ? "#1a7f37" : "#c41c1c", fontSize: 13 }}>{msg.text}</p>}
      </div>

      <table style={{ width: "100%", borderCollapse: "collapse", background: "#fff", borderRadius: 10, overflow: "hidden", boxShadow: "0 1px 3px rgba(0,0,0,.08)", marginBottom: 32 }}>
        <thead style={{ background: "#f8f9fa" }}>
          <tr>{["Nom", "Email", "Rejoint le", "Statut"].map((h) => (
            <th key={h} style={{ padding: "10px 16px", textAlign: "left", fontSize: 12, color: "#666", fontWeight: 600, textTransform: "uppercase" }}>{h}</th>
          ))}</tr>
        </thead>
        <tbody>
          {members?.map((m) => (
            <tr key={m.id} style={{ borderTop: "1px solid #f0f0f0" }}>
              <td style={{ padding: "12px 16px", fontWeight: 500 }}>{m.full_name}</td>
              <td style={{ padding: "12px 16px", color: "#666", fontSize: 13 }}>{m.email}</td>
              <td style={{ padding: "12px 16px", color: "#999", fontSize: 13 }}>{new Date(m.joined_at).toLocaleDateString("fr-FR")}</td>
              <td style={{ padding: "12px 16px" }}><Badge status={m.is_active ? "active" : "cancelled"} /></td>
            </tr>
          ))}
          {!members?.length && (
            <tr><td colSpan={4} style={{ padding: 24, textAlign: "center", color: "#aaa" }}>Aucun membre</td></tr>
          )}
        </tbody>
      </table>

      <h2 style={{ fontSize: 16, fontWeight: 600, marginBottom: 12 }}>Factures</h2>
      <table style={{ width: "100%", borderCollapse: "collapse", background: "#fff", borderRadius: 10, overflow: "hidden", boxShadow: "0 1px 3px rgba(0,0,0,.08)" }}>
        <thead style={{ background: "#f8f9fa" }}>
          <tr>{["Période", "Montant", "Statut", "Émise le"].map((h) => (
            <th key={h} style={{ padding: "10px 16px", textAlign: "left", fontSize: 12, color: "#666", fontWeight: 600, textTransform: "uppercase" }}>{h}</th>
          ))}</tr>
        </thead>
        <tbody>
          {invoices?.map((inv) => (
            <tr key={inv.id} style={{ borderTop: "1px solid #f0f0f0" }}>
              <td style={{ padding: "12px 16px", color: "#666", fontSize: 13 }}>{inv.period_start} → {inv.period_end}</td>
              <td style={{ padding: "12px 16px", fontWeight: 600 }}>{inv.amount.toFixed(2)} €</td>
              <td style={{ padding: "12px 16px" }}><Badge status={inv.status} /></td>
              <td style={{ padding: "12px 16px", color: "#999", fontSize: 13 }}>{new Date(inv.issued_at).toLocaleDateString("fr-FR")}</td>
            </tr>
          ))}
          {!invoices?.length && (
            <tr><td colSpan={4} style={{ padding: 24, textAlign: "center", color: "#aaa" }}>Aucune facture</td></tr>
          )}
        </tbody>
      </table>
    </div>
  );
}
