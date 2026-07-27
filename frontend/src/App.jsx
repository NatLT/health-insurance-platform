import { Routes, Route } from "react-router-dom";
import Navbar from "./components/Navbar";
import Dashboard from "./pages/Dashboard";
import Companies from "./pages/Companies";
import CompanyDetail from "./pages/CompanyDetail";
import Invoices from "./pages/Invoices";
import Claims from "./pages/Claims";
import Plans from "./pages/Plans";

export default function App() {
  return (
    <div style={{ minHeight: "100vh" }}>
      <Navbar />
      <main style={{ maxWidth: 1200, margin: "0 auto" }}>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/companies" element={<Companies />} />
          <Route path="/companies/:id" element={<CompanyDetail />} />
          <Route path="/invoices" element={<Invoices />} />
          <Route path="/claims" element={<Claims />} />
          <Route path="/plans" element={<Plans />} />
        </Routes>
      </main>
    </div>
  );
}
