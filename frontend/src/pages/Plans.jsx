import { useFetch } from "../hooks/useFetch";

export default function Plans() {
  const { data: plans, loading } = useFetch("/api/plans/");

  return (
    <div style={{ padding: 32 }}>
      <h1 style={{ fontSize: 24, fontWeight: 700, marginBottom: 24 }}>Plans tarifaires</h1>
      {loading ? <p>Chargement…</p> : (
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(300px, 1fr))", gap: 20 }}>
          {plans?.map((p) => (
            <div key={p.id} style={{ background: "#fff", borderRadius: 12, padding: 24, boxShadow: "0 1px 3px rgba(0,0,0,.08)" }}>
              <div style={{ fontWeight: 700, fontSize: 20, marginBottom: 4 }}>{p.name}</div>
              <div style={{ fontSize: 28, fontWeight: 700, color: "#1a1a2e", marginBottom: 16 }}>
                {p.price_per_member.toFixed(2)} €
                <span style={{ fontSize: 14, color: "#999", fontWeight: 400 }}> / membre / mois</span>
              </div>
              {p.description && <p style={{ color: "#666", fontSize: 14, marginBottom: 16 }}>{p.description}</p>}
              <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
                {Object.entries(p.coverage).map(([key, pct]) => (
                  <div key={key} style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                    <span style={{ fontSize: 13, color: "#555", textTransform: "capitalize" }}>{key}</span>
                    <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                      <div style={{ width: 80, height: 6, background: "#f0f0f0", borderRadius: 3 }}>
                        <div style={{ width: `${pct}%`, height: "100%", background: "#1a56db", borderRadius: 3 }} />
                      </div>
                      <span style={{ fontSize: 13, fontWeight: 600, width: 36, textAlign: "right" }}>{pct}%</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
