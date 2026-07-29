import { useFetch } from "../hooks/useFetch";

function StatCard({ label, value, sub }) {
  return (
    <div style={{ background: "#fff", borderRadius: 12, padding: 24, boxShadow: "0 1px 3px rgba(0,0,0,.08)" }}>
      <div style={{ color: "#666", fontSize: 13, marginBottom: 8 }}>{label}</div>
      <div style={{ fontSize: 32, fontWeight: 700 }}>{value ?? "—"}</div>
      {sub && <div style={{ color: "#999", fontSize: 12, marginTop: 4 }}>{sub}</div>}
    </div>
  );
}

export default function Dashboard() {
  const { data: companies } = useFetch("/api/companies/");
  const { data: invoicesResp } = useFetch("/api/invoices/");
  const { data: claimsResp } = useFetch("/api/claims/");

  const invoices = invoicesResp?.items ?? invoicesResp;
  const claims = claimsResp?.items ?? claimsResp;

  const pending = invoices?.filter((i) => i.status === "pending").length;
  const pendingClaims = claims?.filter((c) => c.status === "pending").length;
  const totalBilled = invoices
    ?.filter((i) => i.status === "paid")
    .reduce((s, i) => s + i.amount, 0)
    .toFixed(2);

  return (
    <div style={{ padding: 32 }}>
      <h1 style={{ fontSize: 24, fontWeight: 700, marginBottom: 24 }}>Dashboard</h1>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 16, marginBottom: 40 }}>
        <StatCard label="Entreprises actives" value={companies?.length} />
        <StatCard label="Factures en attente" value={pending} sub="à encaisser" />
        <StatCard label="Remboursements en attente" value={pendingClaims} />
        <StatCard label="Total encaissé" value={totalBilled ? `${totalBilled} €` : "0 €"} sub="factures payées" />
      </div>

      <h2 style={{ fontSize: 16, fontWeight: 600, marginBottom: 12 }}>Dernières factures</h2>
      <table style={{ width: "100%", borderCollapse: "collapse", background: "#fff", borderRadius: 10, overflow: "hidden", boxShadow: "0 1px 3px rgba(0,0,0,.08)" }}>
        <thead style={{ background: "#f8f9fa" }}>
          <tr>{["Entreprise", "Période", "Montant", "Statut", "Émise le"].map((h) => (
            <th key={h} style={{ padding: "10px 16px", textAlign: "left", fontSize: 12, color: "#666", fontWeight: 600, textTransform: "uppercase" }}>{h}</th>
          ))}</tr>
        </thead>
        <tbody>
          {invoices?.slice(0, 8).map((inv) => (
            <tr key={inv.id} style={{ borderTop: "1px solid #f0f0f0" }}>
              <td style={{ padding: "12px 16px", fontWeight: 500 }}>{inv.company_name}</td>
              <td style={{ padding: "12px 16px", color: "#666", fontSize: 13 }}>{inv.period_start} → {inv.period_end}</td>
              <td style={{ padding: "12px 16px", fontWeight: 600 }}>{inv.amount.toFixed(2)} €</td>
              <td style={{ padding: "12px 16px" }}><StatusBadge status={inv.status} /></td>
              <td style={{ padding: "12px 16px", color: "#999", fontSize: 13 }}>{new Date(inv.issued_at).toLocaleDateString("fr-FR")}</td>
            </tr>
          ))}
          {!invoices?.length && (
            <tr><td colSpan={5} style={{ padding: 24, textAlign: "center", color: "#aaa" }}>Aucune facture</td></tr>
          )}
        </tbody>
      </table>
    </div>
  );
}

function StatusBadge({ status }) {
  const colors = { pending: "#fff3cd", paid: "#e6f4ea", failed: "#fde8e8", void: "#f0f0f0" };
  const text = { pending: "#856404", paid: "#1a7f37", failed: "#c41c1c", void: "#666" };
  return (
    <span style={{ background: colors[status] || "#f0f0f0", color: text[status] || "#333", padding: "2px 10px", borderRadius: 20, fontSize: 12, fontWeight: 600 }}>
      {status}
    </span>
  );
}
