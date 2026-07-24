const COLORS = {
  active: "#e6f4ea #1a7f37",
  pending: "#fff3cd #856404",
  paid: "#e6f4ea #1a7f37",
  failed: "#fde8e8 #c41c1c",
  void: "#f0f0f0 #666",
  cancelled: "#fde8e8 #c41c1c",
  suspended: "#fff3cd #856404",
  approved: "#e6f4ea #1a7f37",
  rejected: "#fde8e8 #c41c1c",
  reimbursed: "#e8f0fe #1a56db",
};

export default function Badge({ status }) {
  const [bg, color] = (COLORS[status] || "#f0f0f0 #333").split(" ");
  return (
    <span style={{
      background: bg, color,
      padding: "2px 10px", borderRadius: 20,
      fontSize: 12, fontWeight: 600, textTransform: "uppercase", letterSpacing: "0.5px",
    }}>
      {status}
    </span>
  );
}
