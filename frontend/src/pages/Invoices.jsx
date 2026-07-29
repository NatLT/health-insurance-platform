import { useState } from "react";
import { useFetch, api } from "../hooks/useFetch";
import Badge from "../components/Badge";

export default function Invoices() {
  const { data: invoicesResp, loading } = useFetch("/api/invoices/");
  const invoices = invoicesResp?.items ?? invoicesResp;
  const { data: subscriptions } = useFetch("/api/subscriptions/");
  const [form, setForm] = useState({ subscription_id: "", year: new Date().getFullYear(), month: new Date().getMonth() + 1 });
  const [expanded, setExpanded] = useState(null);
  const [msg, setMsg] = useState(null);

  async function generate(e) {
    e.preventDefault();
    try {
      await api("POST", "/invoices/generate", {
        subscription_id: Number(form.subscription_id),
        year: Number(form.year),
        month: Number(form.month),
      });
      setMsg({ ok: true, text: "Facture générée" });
      window.location.reload();
    } catch (err) {
      setMsg({ ok: false, text: err.message });
    }
  }

  async function markPaid(id) {
    await api("PATCH", `/invoices/${id}/mark-paid`);
    window.location.reload();
  }

  return (
    <div style={{ padding: 32 }}>
      <h1 style={{ fontSize: 24, fontWeight: 700, marginBottom: 24 }}>Factures</h1>

      {/* Generate invoice */}
      <div style={{ background: "#fff", borderRadius: 12, padding: 24, marginBottom: 32, boxShadow: "0 1px 3px rgba(0,0,0,.08)" }}>
        <h2 style={{ fontSize: 16, fontWeight: 600, marginBottom: 16 }}>Générer une facture</h2>
        <form onSubmit={generate} style={{ display: "flex", gap: 12, alignItems: "flex-end" }}>
          <label style={{ display: "flex", flexDirection: "column", gap: 4, flex: "2 1 200px" }}>
            <span style={{ fontSize: 12, color: "#666" }}>Souscription</span>
            <select value={form.subscription_id} onChange={(e) => setForm({ ...form, subscription_id: e.target.value })}
              required style={{ padding: "8px 12px", border: "1px solid #ddd", borderRadius: 6, fontSize: 14 }}>
              <option value="">— choisir —</option>
              {subscriptions?.map((s) => (
                <option key={s.id} value={s.id}>{s.company_name} · {s.plan.name}</option>
              ))}
            </select>
          </label>
          <label style={{ display: "flex", flexDirection: "column", gap: 4 }}>
            <span style={{ fontSize: 12, color: "#666" }}>Année</span>
            <input type="number" value={form.year} onChange={(e) => setForm({ ...form, year: e.target.value })}
              style={{ padding: "8px 12px", border: "1px solid #ddd", borderRadius: 6, width: 90, fontSize: 14 }} />
          </label>
          <label style={{ display: "flex", flexDirection: "column", gap: 4 }}>
            <span style={{ fontSize: 12, color: "#666" }}>Mois</span>
            <input type="number" min={1} max={12} value={form.month} onChange={(e) => setForm({ ...form, month: e.target.value })}
              style={{ padding: "8px 12px", border: "1px solid #ddd", borderRadius: 6, width: 70, fontSize: 14 }} />
          </label>
          <button type="submit" style={{ padding: "9px 20px", background: "#1a1a2e", color: "#fff", border: "none", borderRadius: 6, cursor: "pointer", fontWeight: 600 }}>
            Générer
          </button>
        </form>
        {msg && <p style={{ marginTop: 12, color: msg.ok ? "#1a7f37" : "#c41c1c", fontSize: 13 }}>{msg.text}</p>}
      </div>

      {/* Invoice list */}
      {loading ? <p>Chargement…</p> : (
        <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          {invoices?.map((inv) => (
            <div key={inv.id} style={{ background: "#fff", borderRadius: 12, padding: 20, boxShadow: "0 1px 3px rgba(0,0,0,.08)" }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <div>
                  <span style={{ fontWeight: 700, fontSize: 16 }}>{inv.company_name}</span>
                  <span style={{ color: "#999", fontSize: 13, marginLeft: 12 }}>{inv.period_start} → {inv.period_end}</span>
                </div>
                <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
                  <span style={{ fontWeight: 700, fontSize: 18 }}>{inv.amount.toFixed(2)} €</span>
                  <Badge status={inv.status} />
                  {inv.status === "pending" && (
                    <button onClick={() => markPaid(inv.id)} style={{ padding: "4px 12px", background: "#e6f4ea", color: "#1a7f37", border: "none", borderRadius: 6, cursor: "pointer", fontSize: 12, fontWeight: 600 }}>
                      Marquer payé
                    </button>
                  )}
                  <button onClick={() => setExpanded(expanded === inv.id ? null : inv.id)}
                    style={{ padding: "4px 10px", background: "#f0f0f0", border: "none", borderRadius: 6, cursor: "pointer", fontSize: 12 }}>
                    {expanded === inv.id ? "▲" : "▼"} Détail
                  </button>
                </div>
              </div>

              {expanded === inv.id && (
                <table style={{ width: "100%", borderCollapse: "collapse", marginTop: 16, fontSize: 13 }}>
                  <thead style={{ background: "#f8f9fa" }}>
                    <tr>{["Membre", "Prix unitaire", "Facteur pro-rata", "Montant"].map((h) => (
                      <th key={h} style={{ padding: "8px 12px", textAlign: "left", color: "#666", fontWeight: 600, fontSize: 11, textTransform: "uppercase" }}>{h}</th>
                    ))}</tr>
                  </thead>
                  <tbody>
                    {inv.line_items.map((li) => (
                      <tr key={li.id} style={{ borderTop: "1px solid #f0f0f0" }}>
                        <td style={{ padding: "8px 12px" }}>{li.description}</td>
                        <td style={{ padding: "8px 12px" }}>{li.unit_price.toFixed(2)} €</td>
                        <td style={{ padding: "8px 12px", color: li.prorate_factor < 1 ? "#856404" : "#1a7f37" }}>
                          {(li.prorate_factor * 100).toFixed(1)} %
                        </td>
                        <td style={{ padding: "8px 12px", fontWeight: 600 }}>{li.amount.toFixed(2)} €</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </div>
          ))}
          {!invoices?.length && <p style={{ color: "#aaa", textAlign: "center", padding: 32 }}>Aucune facture générée</p>}
        </div>
      )}
    </div>
  );
}
