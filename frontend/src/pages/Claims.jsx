import { useState } from "react";
import { useFetch, api } from "../hooks/useFetch";
import Badge from "../components/Badge";

const CATEGORIES = ["general", "specialist", "dental", "optical", "pharmacy", "hospital"];

export default function Claims() {
  const { data: claimsResp, loading } = useFetch("/api/claims/");
  const claims = claimsResp?.items ?? claimsResp;
  const { data: companies } = useFetch("/api/companies/");
  const [selectedCompany, setSelectedCompany] = useState("");
  const { data: members } = useFetch(selectedCompany ? `/api/companies/${selectedCompany}/members` : null);
  const [form, setForm] = useState({ member_id: "", category: "general", amount_claimed: "", description: "" });
  const [msg, setMsg] = useState(null);

  async function submitClaim(e) {
    e.preventDefault();
    try {
      await api("POST", "/claims/", { ...form, amount_claimed: Number(form.amount_claimed), member_id: Number(form.member_id) });
      setMsg({ ok: true, text: "Demande soumise" });
      window.location.reload();
    } catch (err) {
      setMsg({ ok: false, text: err.message });
    }
  }

  async function action(claimId, act, body) {
    try {
      await api("PATCH", `/claims/${claimId}/${act}`, body);
      window.location.reload();
    } catch (err) {
      alert(err.message);
    }
  }

  return (
    <div style={{ padding: 32 }}>
      <h1 style={{ fontSize: 24, fontWeight: 700, marginBottom: 24 }}>Remboursements</h1>

      {/* Submit claim */}
      <div style={{ background: "#fff", borderRadius: 12, padding: 24, marginBottom: 32, boxShadow: "0 1px 3px rgba(0,0,0,.08)" }}>
        <h2 style={{ fontSize: 16, fontWeight: 600, marginBottom: 16 }}>Nouvelle demande</h2>
        <form onSubmit={submitClaim} style={{ display: "flex", gap: 12, flexWrap: "wrap", alignItems: "flex-end" }}>
          <label style={{ display: "flex", flexDirection: "column", gap: 4, flex: "1 1 160px" }}>
            <span style={{ fontSize: 12, color: "#666" }}>Entreprise</span>
            <select value={selectedCompany} onChange={(e) => setSelectedCompany(e.target.value)} required
              style={{ padding: "8px 12px", border: "1px solid #ddd", borderRadius: 6, fontSize: 14 }}>
              <option value="">—</option>
              {companies?.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
            </select>
          </label>
          <label style={{ display: "flex", flexDirection: "column", gap: 4, flex: "1 1 160px" }}>
            <span style={{ fontSize: 12, color: "#666" }}>Membre</span>
            <select value={form.member_id} onChange={(e) => setForm({ ...form, member_id: e.target.value })} required
              style={{ padding: "8px 12px", border: "1px solid #ddd", borderRadius: 6, fontSize: 14 }}>
              <option value="">—</option>
              {members?.filter((m) => m.is_active).map((m) => <option key={m.id} value={m.id}>{m.full_name}</option>)}
            </select>
          </label>
          <label style={{ display: "flex", flexDirection: "column", gap: 4, flex: "1 1 140px" }}>
            <span style={{ fontSize: 12, color: "#666" }}>Catégorie</span>
            <select value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })}
              style={{ padding: "8px 12px", border: "1px solid #ddd", borderRadius: 6, fontSize: 14 }}>
              {CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}
            </select>
          </label>
          <label style={{ display: "flex", flexDirection: "column", gap: 4, flex: "1 1 100px" }}>
            <span style={{ fontSize: 12, color: "#666" }}>Montant (€)</span>
            <input type="number" step="0.01" min="0.01" value={form.amount_claimed}
              onChange={(e) => setForm({ ...form, amount_claimed: e.target.value })} required
              style={{ padding: "8px 12px", border: "1px solid #ddd", borderRadius: 6, fontSize: 14 }} />
          </label>
          <label style={{ display: "flex", flexDirection: "column", gap: 4, flex: "2 1 200px" }}>
            <span style={{ fontSize: 12, color: "#666" }}>Description</span>
            <input value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })}
              style={{ padding: "8px 12px", border: "1px solid #ddd", borderRadius: 6, fontSize: 14 }} />
          </label>
          <button type="submit" style={{ padding: "9px 20px", background: "#1a1a2e", color: "#fff", border: "none", borderRadius: 6, cursor: "pointer", fontWeight: 600 }}>
            Soumettre
          </button>
        </form>
        {msg && <p style={{ marginTop: 12, color: msg.ok ? "#1a7f37" : "#c41c1c", fontSize: 13 }}>{msg.text}</p>}
      </div>

      {/* Claims list */}
      {loading ? <p>Chargement…</p> : (
        <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
          {claims?.map((c) => (
            <div key={c.id} style={{ background: "#fff", borderRadius: 12, padding: 18, boxShadow: "0 1px 3px rgba(0,0,0,.08)", display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 12 }}>
              <div>
                <span style={{ fontWeight: 600 }}>{c.member_name}</span>
                <span style={{ color: "#999", fontSize: 13, marginLeft: 10 }}>{c.category}</span>
                {c.description && <span style={{ color: "#aaa", fontSize: 12, marginLeft: 8 }}>— {c.description}</span>}
              </div>
              <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
                <span style={{ fontSize: 14 }}>{c.amount_claimed.toFixed(2)} € demandé</span>
                {c.amount_reimbursed && (
                  <span style={{ fontWeight: 700, color: "#1a7f37" }}>→ {c.amount_reimbursed.toFixed(2)} € remboursé</span>
                )}
                <Badge status={c.status} />
                {c.status === "pending" && (
                  <>
                    <button onClick={() => action(c.id, "approve")} style={{ padding: "4px 10px", background: "#e6f4ea", color: "#1a7f37", border: "none", borderRadius: 6, cursor: "pointer", fontSize: 12, fontWeight: 600 }}>Approuver</button>
                    <button onClick={() => action(c.id, "reject", { reason: prompt("Raison du refus ?") || "—" })} style={{ padding: "4px 10px", background: "#fde8e8", color: "#c41c1c", border: "none", borderRadius: 6, cursor: "pointer", fontSize: 12, fontWeight: 600 }}>Refuser</button>
                  </>
                )}
                {c.status === "approved" && (
                  <button onClick={() => action(c.id, "reimburse")} style={{ padding: "4px 10px", background: "#e8f0fe", color: "#1a56db", border: "none", borderRadius: 6, cursor: "pointer", fontSize: 12, fontWeight: 600 }}>Rembourser</button>
                )}
              </div>
            </div>
          ))}
          {!claims?.length && <p style={{ color: "#aaa", textAlign: "center", padding: 32 }}>Aucune demande de remboursement</p>}
        </div>
      )}
    </div>
  );
}
