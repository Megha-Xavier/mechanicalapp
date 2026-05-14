// import { useState, useEffect, useCallback } from "react";
// import { useNavigate } from "react-router-dom";

// const today = new Date().toISOString().split("T")[0];

// function getWeekRange() {
//   const now = new Date();
//   const start = new Date(now);
//   start.setDate(now.getDate() - now.getDay());
//   const end = new Date(start);
//   end.setDate(start.getDate() + 6);
//   return {
//     start: start.toISOString().split("T")[0],
//     end: end.toISOString().split("T")[0],
//   };
// }

// function formatDate(d) {
//   if (!d) return "—";
//   const dt = new Date(d + "T00:00:00");
//   return dt.toLocaleDateString("en-IN", {
//     weekday: "short",
//     day: "numeric",
//     month: "short",
//     year: "numeric",
//   });
// }

// // ── Styles ────────────────────────────────────────────────────────────────────
// const s = {
//   header: {
//     background: "#1e293b",
//     padding: "18px 32px",
//     display: "flex",
//     alignItems: "center",
//     justifyContent: "space-between",
//     borderBottom: "1px solid #334155",
//     position: "sticky",
//     top: 0,
//     zIndex: 10,
//   },
//   logo: { fontSize: "1.5rem", fontWeight: 700, color: "#f8fafc" },
//   logoSpan: { color: "#3b82f6" },
//   headerRight: { display: "flex", alignItems: "center", gap: "16px" },
//   liveBadge: {
//     display: "flex",
//     alignItems: "center",
//     gap: "6px",
//     background: "rgba(16,185,129,0.15)",
//     border: "1px solid rgba(16,185,129,0.3)",
//     color: "#34d399",
//     padding: "6px 14px",
//     borderRadius: "20px",
//     fontSize: "0.8rem",
//     fontWeight: 600,
//   },
//   dot: {
//     width: "8px",
//     height: "8px",
//     background: "#34d399",
//     borderRadius: "50%",
//     animation: "blink 1.5s ease-in-out infinite",
//   },
//   btnRefresh: {
//     background: "#3b82f6",
//     color: "white",
//     border: "none",
//     padding: "8px 18px",
//     borderRadius: "8px",
//     cursor: "pointer",
//     fontSize: "0.85rem",
//     fontWeight: 600,
//   },
//   btnHome: {
//     background: "rgba(99,102,241,0.15)",
//     color: "#a5b4fc",
//     border: "1px solid rgba(99,102,241,0.35)",
//     padding: "8px 18px",
//     borderRadius: "8px",
//     cursor: "pointer",
//     fontSize: "0.85rem",
//     fontWeight: 600,
//   },
//   main: { padding: "32px", maxWidth: "1200px", margin: "0 auto" },
//   stats: {
//     display: "grid",
//     gridTemplateColumns: "repeat(auto-fit,minmax(180px,1fr))",
//     gap: "16px",
//     marginBottom: "32px",
//   },
//   statCard: {
//     background: "#1e293b",
//     borderRadius: "12px",
//     padding: "20px 24px",
//     border: "1px solid #334155",
//   },
//   statLabel: {
//     fontSize: "0.8rem",
//     color: "#64748b",
//     textTransform: "uppercase",
//     letterSpacing: "0.05em",
//   },
//   statValue: {
//     fontSize: "2rem",
//     fontWeight: 700,
//     color: "#f8fafc",
//     marginTop: "4px",
//   },
//   statSub: { fontSize: "0.8rem", color: "#94a3b8", marginTop: "2px" },
//   tableWrap: {
//     background: "#1e293b",
//     borderRadius: "16px",
//     border: "1px solid #334155",
//     overflow: "hidden",
//   },
//   tableHeader: {
//     padding: "20px 24px",
//     display: "flex",
//     alignItems: "center",
//     justifyContent: "space-between",
//     borderBottom: "1px solid #334155",
//   },
//   tableTitle: { fontSize: "1.1rem", fontWeight: 700, color: "#f8fafc" },
//   searchInput: {
//     background: "#0f172a",
//     border: "1px solid #334155",
//     color: "#e2e8f0",
//     padding: "8px 14px",
//     borderRadius: "8px",
//     fontSize: "0.85rem",
//     width: "220px",
//     outline: "none",
//   },
//   table: { width: "100%", borderCollapse: "collapse" },
//   th: {
//     background: "#0f172a",
//     padding: "12px 16px",
//     textAlign: "left",
//     fontSize: "0.75rem",
//     textTransform: "uppercase",
//     letterSpacing: "0.06em",
//     color: "#64748b",
//     fontWeight: 600,
//   },
//   statusBadge: {
//     padding: "3px 10px",
//     borderRadius: "6px",
//     fontSize: "0.75rem",
//     fontWeight: 600,
//     textTransform: "uppercase",
//   },
//   statusPending: {
//     background: "rgba(239,68,68,0.15)",
//     color: "#f87171",
//   },
//   statusCompleted: {
//     background: "rgba(16,185,129,0.15)",
//     color: "#34d399",
//   },
//   td: {
//     padding: "14px 16px",
//     fontSize: "0.88rem",
//     borderBottom: "1px solid #1e293b",
//     color: "#cbd5e1",
//   },
//   idBadge: {
//     background: "rgba(99,102,241,0.15)",
//     color: "#a5b4fc",
//     padding: "3px 8px",
//     borderRadius: "6px",
//     fontFamily: "monospace",
//     fontSize: "0.8rem",
//   },
//   timeBadge: {
//     background: "rgba(59,130,246,0.12)",
//     color: "#93c5fd",
//     padding: "3px 10px",
//     borderRadius: "6px",
//     fontSize: "0.82rem",
//     whiteSpace: "nowrap",
//   },
//   btnDelete: {
//     background: "transparent",
//     border: "1px solid #ef4444",
//     color: "#ef4444",
//     padding: "5px 12px",
//     borderRadius: "6px",
//     cursor: "pointer",
//     fontSize: "0.8rem",
//   },
//   emptyState: { textAlign: "center", padding: "60px 20px", color: "#475569" },
//   loading: {
//     textAlign: "center",
//     padding: "40px",
//     color: "#64748b",
//     fontSize: "0.95rem",
//   },
// };

// // ── Component ─────────────────────────────────────────────────────────────────
// export default function DashboardPage() {
//   const navigate = useNavigate();
//   const [appointments, setAppointments] = useState([]);
//   const [filtered, setFiltered] = useState([]);
//   const [search, setSearch] = useState("");
//   const [loading, setLoading] = useState(true);
//   const [error, setError] = useState(false);
//   const [slots, setSlots] = useState("—");
//   const [stats, setStats] = useState({ total: "—", today: "—", week: "—" });

//   const load = useCallback(async () => {
//     try {
//       const res = await fetch("/api/appointments");
//       const data = await res.json();
//       const appts = data.appointments || [];
//       setAppointments(appts);
//       setFiltered(appts);
//       setError(false);

//       // Stats
//       const { end } = getWeekRange();
//       const todayCount = appts.filter(
//         (a) => a.appointment_date === today,
//       ).length;
//       const weekCount = appts.filter(
//         (a) => a.appointment_date >= today && a.appointment_date <= end,
//       ).length;
//       setStats({ total: appts.length, today: todayCount, week: weekCount });
//     } catch {
//       setError(true);
//     } finally {
//       setLoading(false);
//     }
//   }, []);

//   const loadSlots = useCallback(async () => {
//     try {
//       const res = await fetch(`/api/slots?date=${today}`);
//       const data = await res.json();
//       setSlots(data.available?.length ?? "—");
//     } catch {}
//   }, []);

//   useEffect(() => {
//     load();
//     loadSlots();
//     const interval = setInterval(() => {
//       load();
//       loadSlots();
//     }, 30000);
//     return () => clearInterval(interval);
//   }, [load, loadSlots]);

//   // Search filter
//   useEffect(() => {
//     if (!search.trim()) {
//       setFiltered(appointments);
//     } else {
//       const q = search.toLowerCase();
//       setFiltered(
//         appointments.filter(
//           (a) =>
//             a.customer_name.toLowerCase().includes(q) ||
//             a.phone.includes(q) ||
//             a.vehicle_make.toLowerCase().includes(q) ||
//             a.vehicle_model.toLowerCase().includes(q),
//         ),
//       );
//     }
//   }, [search, appointments]);

//   const deleteAppt = async (id) => {
//     if (!window.confirm(`Cancel appointment ${id}? This cannot be undone.`))
//       return;
//     try {
//       await fetch(`/api/appointments/${id}`, { method: "DELETE" });
//       await load();
//     } catch {
//       alert("Failed to cancel. Please try again.");
//     }
//   };

//   const todayLabel = new Date().toLocaleDateString("en-IN", {
//     weekday: "short",
//     month: "short",
//     day: "numeric",
//   });

//   return (
//     <div style={{ background: "#0f172a", minHeight: "100vh" }}>
//       {/* Header */}
//       <header style={s.header}>
//         <div style={s.logo}>
//           🔧 Mech<span style={s.logoSpan}>Serve</span> Dashboard
//         </div>
//         <div style={s.headerRight}>
//           <div style={s.liveBadge}>
//             <div style={s.dot} /> Live
//           </div>
//           <button style={s.btnHome} onClick={() => navigate("/")}>
//             🏠 Home
//           </button>
//           <button
//             style={s.btnRefresh}
//             onClick={() => {
//               load();
//               loadSlots();
//             }}
//           >
//             ↻ Refresh
//           </button>
//         </div>
//       </header>

//       <main style={s.main}>
//         {/* Stats */}
//         <div style={s.stats}>
//           <div style={s.statCard}>
//             <div style={s.statLabel}>Total Appointments</div>
//             <div style={s.statValue}>{stats.total}</div>
//             <div style={s.statSub}>All time</div>
//           </div>
//           <div style={s.statCard}>
//             <div style={s.statLabel}>Today</div>
//             <div style={s.statValue}>{stats.today}</div>
//             <div style={s.statSub}>{todayLabel}</div>
//           </div>
//           <div style={s.statCard}>
//             <div style={s.statLabel}>This Week</div>
//             <div style={s.statValue}>{stats.week}</div>
//             <div style={s.statSub}>Upcoming</div>
//           </div>
//           <div style={s.statCard}>
//             <div style={s.statLabel}>Available Slots Today</div>
//             <div style={s.statValue}>{slots}</div>
//             <div style={s.statSub}>Out of 6 slots</div>
//           </div>
//         </div>

//         {/* Table */}
//         <div style={s.tableWrap}>
//           <div style={s.tableHeader}>
//             <div style={s.tableTitle}>📋 Appointments</div>
//             <input
//               style={s.searchInput}
//               type="text"
//               placeholder="🔍 Search customer..."
//               value={search}
//               onChange={(e) => setSearch(e.target.value)}
//             />
//           </div>

//           {loading ? (
//             <div style={s.loading}>Loading appointments...</div>
//           ) : error ? (
//             <div style={s.loading}>
//               ⚠️ Failed to load. Is the backend running?
//             </div>
//           ) : filtered.length === 0 ? (
//             <div style={s.emptyState}>
//               <div style={{ fontSize: "3rem", marginBottom: "12px" }}>📭</div>
//               <p>No appointments found.</p>
//             </div>
//           ) : (
//             <table style={s.table}>
//               <thead>
//                 <tr>
//                   {[
//                     "ID",
//                     "Customer",
//                     "Phone",
//                     "Vehicle",
//                     "Problem",
//                     "Date",
//                     "Time",
//                     "Status",
//                     "Action",
//                   ].map((h) => (
//                     <th key={h} style={s.th}>
//                       {h}
//                     </th>
//                   ))}
//                 </tr>
//               </thead>
//               <tbody>
//                 {filtered.map((a) => {
//                   const isToday = a.appointment_date === today;
//                   const tdStyle = {
//                     ...s.td,
//                     background: isToday ? "rgba(16,185,129,0.04)" : undefined,
//                   };
//                   return (
//                     <tr key={a.id}>
//                       <td style={tdStyle}>
//                         <span style={s.idBadge}>{a.id}</span>
//                       </td>
//                       <td style={tdStyle}>
//                         <strong>{a.customer_name}</strong>
//                         <br />
//                         <small style={{ color: "#64748b" }}>{a.email}</small>
//                       </td>
//                       <td style={tdStyle}>{a.phone}</td>
//                       <td style={tdStyle}>
//                         {a.vehicle_year} {a.vehicle_make} {a.vehicle_model}
//                       </td>
//                       <td
//                         style={{
//                           ...tdStyle,
//                           maxWidth: "200px",
//                           whiteSpace: "nowrap",
//                           overflow: "hidden",
//                           textOverflow: "ellipsis",
//                         }}
//                         title={a.problem_description}
//                       >
//                         {a.problem_description}
//                       </td>
//                       <td style={tdStyle}>{formatDate(a.appointment_date)}</td>
//                       <td style={tdStyle}>
//                         <span style={s.timeBadge}>{a.appointment_time}</span>
//                       </td>
//                       <td style={tdStyle}>
//                         {a.status === "completed" ? (
//                           <span style={{ ...s.statusBadge, ...s.statusCompleted }}>
//                             ✓ Completed
//                           </span>
//                         ) : (
//                           <span style={{ ...s.statusBadge, ...s.statusPending }}>
//                             ○ Pending
//                           </span>
//                         )}
//                       </td>
//                       <td style={tdStyle}>
//                         <button
//                           style={s.btnDelete}
//                           onClick={() => deleteAppt(a.id)}
//                         >
//                           ✕ Cancel
//                         </button>
//                       </td>
//                     </tr>
//                   );
//                 })}
//               </tbody>
//             </table>
//           )}
//         </div>
//       </main>
//     </div>
//   );
// }
// working not peding
import { useState, useEffect, useCallback } from "react";
import { useNavigate } from "react-router-dom";

const today = new Date().toISOString().split("T")[0];

function getWeekRange() {
  const now = new Date();
  const start = new Date(now);
  start.setDate(now.getDate() - now.getDay());
  const end = new Date(start);
  end.setDate(start.getDate() + 6);
  return {
    start: start.toISOString().split("T")[0],
    end: end.toISOString().split("T")[0],
  };
}

function formatDate(d) {
  if (!d || d === "TBD") return "—";
  const dt = new Date(d + "T00:00:00");
  return dt.toLocaleDateString("en-IN", {
    weekday: "short",
    day: "numeric",
    month: "short",
    year: "numeric",
  });
}

// Show "—" for placeholder values inserted when a call cuts early
function displayField(val) {
  // if (!val || val === "N/A" || val === "Unknown" || val === "TBD") return "—";
  if (!val || val === "N/A" || val === "TBD") return "—";
  return val;
}

// ── Styles ────────────────────────────────────────────────────────────────────
const s = {
  header: {
    background: "#1e293b",
    padding: "18px 32px",
    display: "flex",
    alignItems: "center",
    justifyContent: "space-between",
    borderBottom: "1px solid #334155",
    position: "sticky",
    top: 0,
    zIndex: 10,
  },
  logo: { fontSize: "1.5rem", fontWeight: 700, color: "#f8fafc" },
  logoSpan: { color: "#3b82f6" },
  headerRight: { display: "flex", alignItems: "center", gap: "16px" },
  liveBadge: {
    display: "flex",
    alignItems: "center",
    gap: "6px",
    background: "rgba(16,185,129,0.15)",
    border: "1px solid rgba(16,185,129,0.3)",
    color: "#34d399",
    padding: "6px 14px",
    borderRadius: "20px",
    fontSize: "0.8rem",
    fontWeight: 600,
  },
  dot: {
    width: "8px",
    height: "8px",
    background: "#34d399",
    borderRadius: "50%",
    animation: "blink 1.5s ease-in-out infinite",
  },
  btnRefresh: {
    background: "#3b82f6",
    color: "white",
    border: "none",
    padding: "8px 18px",
    borderRadius: "8px",
    cursor: "pointer",
    fontSize: "0.85rem",
    fontWeight: 600,
  },
  btnHome: {
    background: "rgba(99,102,241,0.15)",
    color: "#a5b4fc",
    border: "1px solid rgba(99,102,241,0.35)",
    padding: "8px 18px",
    borderRadius: "8px",
    cursor: "pointer",
    fontSize: "0.85rem",
    fontWeight: 600,
  },
  main: { padding: "32px", maxWidth: "1200px", margin: "0 auto" },
  stats: {
    display: "grid",
    gridTemplateColumns: "repeat(auto-fit,minmax(180px,1fr))",
    gap: "16px",
    marginBottom: "32px",
  },
  statCard: {
    background: "#1e293b",
    borderRadius: "12px",
    padding: "20px 24px",
    border: "1px solid #334155",
  },
  statLabel: {
    fontSize: "0.8rem",
    color: "#64748b",
    textTransform: "uppercase",
    letterSpacing: "0.05em",
  },
  statValue: {
    fontSize: "2rem",
    fontWeight: 700,
    color: "#f8fafc",
    marginTop: "4px",
  },
  statSub: { fontSize: "0.8rem", color: "#94a3b8", marginTop: "2px" },
  tableWrap: {
    background: "#1e293b",
    borderRadius: "16px",
    border: "1px solid #334155",
    overflow: "hidden",
  },
  tableHeader: {
    padding: "20px 24px",
    display: "flex",
    alignItems: "center",
    justifyContent: "space-between",
    borderBottom: "1px solid #334155",
  },
  tableTitle: { fontSize: "1.1rem", fontWeight: 700, color: "#f8fafc" },
  searchInput: {
    background: "#0f172a",
    border: "1px solid #334155",
    color: "#e2e8f0",
    padding: "8px 14px",
    borderRadius: "8px",
    fontSize: "0.85rem",
    width: "220px",
    outline: "none",
  },
  table: { width: "100%", borderCollapse: "collapse" },
  th: {
    background: "#0f172a",
    padding: "12px 16px",
    textAlign: "left",
    fontSize: "0.75rem",
    textTransform: "uppercase",
    letterSpacing: "0.06em",
    color: "#64748b",
    fontWeight: 600,
  },
  td: {
    padding: "14px 16px",
    fontSize: "0.88rem",
    borderBottom: "1px solid #1e293b",
    color: "#cbd5e1",
  },
  idBadge: {
    background: "rgba(99,102,241,0.15)",
    color: "#a5b4fc",
    padding: "3px 8px",
    borderRadius: "6px",
    fontFamily: "monospace",
    fontSize: "0.8rem",
  },
  timeBadge: {
    background: "rgba(59,130,246,0.12)",
    color: "#93c5fd",
    padding: "3px 10px",
    borderRadius: "6px",
    fontSize: "0.82rem",
    whiteSpace: "nowrap",
  },
  statusCompleted: {
    background: "rgba(16,185,129,0.15)",
    color: "#34d399",
    border: "1px solid rgba(16,185,129,0.3)",
    padding: "3px 10px",
    borderRadius: "6px",
    fontSize: "0.78rem",
    fontWeight: 600,
    whiteSpace: "nowrap",
  },
  statusPending: {
    background: "rgba(245,158,11,0.15)",
    color: "#fbbf24",
    border: "1px solid rgba(245,158,11,0.3)",
    padding: "3px 10px",
    borderRadius: "6px",
    fontSize: "0.78rem",
    fontWeight: 600,
    whiteSpace: "nowrap",
  },
  pendingRowAccent: {
    borderLeft: "3px solid #fbbf24",
  },
  filterBar: {
    display: "flex",
    gap: "8px",
    alignItems: "center",
  },
  filterBtn: {
    padding: "6px 14px",
    borderRadius: "20px",
    border: "1px solid #334155",
    background: "transparent",
    color: "#94a3b8",
    cursor: "pointer",
    fontSize: "0.8rem",
    fontWeight: 600,
    transition: "all 0.2s",
  },
  filterBtnActive: {
    background: "rgba(59,130,246,0.2)",
    border: "1px solid rgba(59,130,246,0.5)",
    color: "#93c5fd",
  },
  pendingBanner: {
    background: "rgba(245,158,11,0.08)",
    border: "1px solid rgba(245,158,11,0.25)",
    borderRadius: "10px",
    padding: "12px 18px",
    marginBottom: "20px",
    color: "#fbbf24",
    fontSize: "0.85rem",
    display: "flex",
    alignItems: "center",
    gap: "10px",
  },
  btnDelete: {
    background: "transparent",
    border: "1px solid #ef4444",
    color: "#ef4444",
    padding: "5px 12px",
    borderRadius: "6px",
    cursor: "pointer",
    fontSize: "0.8rem",
  },
  emptyState: { textAlign: "center", padding: "60px 20px", color: "#475569" },
  loading: {
    textAlign: "center",
    padding: "40px",
    color: "#64748b",
    fontSize: "0.95rem",
  },
};

// ── Component ─────────────────────────────────────────────────────────────────
export default function DashboardPage() {
  const navigate = useNavigate();
  const [appointments, setAppointments] = useState([]);
  const [filtered, setFiltered] = useState([]);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("all"); // "all" | "pending" | "completed"
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);
  const [slots, setSlots] = useState("—");
  const [stats, setStats] = useState({
    total: "—",
    today: "—",
    week: "—",
    pending: "—",
  });

  const load = useCallback(async () => {
    try {
      const res = await fetch("/api/appointments");
      const data = await res.json();
      const appts = data.appointments || [];
      setAppointments(appts);
      setError(false);

      // Stats
      const { end } = getWeekRange();
      const todayCount = appts.filter(
        (a) => a.appointment_date === today,
      ).length;
      const weekCount = appts.filter(
        (a) => a.appointment_date >= today && a.appointment_date <= end,
      ).length;
      const pendingCount = appts.filter((a) => a.status === "pending").length;
      setStats({
        total: appts.length,
        today: todayCount,
        week: weekCount,
        pending: pendingCount,
      });
    } catch {
      setError(true);
    } finally {
      setLoading(false);
    }
  }, []);

  const loadSlots = useCallback(async () => {
    try {
      const res = await fetch(`/api/slots?date=${today}`);
      const data = await res.json();
      setSlots(data.available?.length ?? "—");
    } catch {}
  }, []);

  useEffect(() => {
    load();
    loadSlots();
    const interval = setInterval(() => {
      load();
      loadSlots();
    }, 30000);
    return () => clearInterval(interval);
  }, [load, loadSlots]);

  // Search + status filter
  useEffect(() => {
    let base = appointments;
    if (statusFilter !== "all") {
      base = base.filter((a) => a.status === statusFilter);
    }
    if (!search.trim()) {
      setFiltered(base);
    } else {
      const q = search.toLowerCase();
      setFiltered(
        base.filter(
          (a) =>
            (a.customer_name || "").toLowerCase().includes(q) ||
            (a.phone || "").includes(q) ||
            (a.vehicle_make || "").toLowerCase().includes(q) ||
            (a.vehicle_model || "").toLowerCase().includes(q),
        ),
      );
    }
  }, [search, statusFilter, appointments]);

  const deleteAppt = async (id) => {
    if (!window.confirm(`Cancel appointment ${id}? This cannot be undone.`))
      return;
    try {
      await fetch(`/api/appointments/${id}`, { method: "DELETE" });
      await load();
    } catch {
      alert("Failed to cancel. Please try again.");
    }
  };

  const todayLabel = new Date().toLocaleDateString("en-IN", {
    weekday: "short",
    month: "short",
    day: "numeric",
  });

  return (
    <div style={{ background: "#0f172a", minHeight: "100vh" }}>
      {/* Header */}
      <header style={s.header}>
        <div style={s.logo}>
          🔧 Mech<span style={s.logoSpan}>Serve</span> Dashboard
        </div>
        <div style={s.headerRight}>
          <div style={s.liveBadge}>
            <div style={s.dot} /> Live
          </div>
          <button style={s.btnHome} onClick={() => navigate("/")}>
            🏠 Home
          </button>
          <button
            style={s.btnRefresh}
            onClick={() => {
              load();
              loadSlots();
            }}
          >
            ↻ Refresh
          </button>
        </div>
      </header>

      <main style={s.main}>
        {/* Stats */}
        <div style={s.stats}>
          <div style={s.statCard}>
            <div style={s.statLabel}>Total Appointments</div>
            <div style={s.statValue}>{stats.total}</div>
            <div style={s.statSub}>All time</div>
          </div>
          <div style={s.statCard}>
            <div style={s.statLabel}>Today</div>
            <div style={s.statValue}>{stats.today}</div>
            <div style={s.statSub}>{todayLabel}</div>
          </div>
          <div style={s.statCard}>
            <div style={s.statLabel}>This Week</div>
            <div style={s.statValue}>{stats.week}</div>
            <div style={s.statSub}>Upcoming</div>
          </div>
          <div style={s.statCard}>
            <div style={s.statLabel}>Available Slots Today</div>
            <div style={s.statValue}>{slots}</div>
            <div style={s.statSub}>Out of 6 slots</div>
          </div>
          <div style={{ ...s.statCard, borderColor: "rgba(245,158,11,0.35)" }}>
            <div style={{ ...s.statLabel, color: "#fbbf24" }}>
              Pending Follow-ups
            </div>
            <div style={{ ...s.statValue, color: "#fbbf24" }}>
              {stats.pending}
            </div>
            <div style={s.statSub}>Call cut early</div>
          </div>
        </div>

        {/* Table */}
        <div style={s.tableWrap}>
          {/* Pending banner */}
          {stats.pending > 0 && (
            <div style={s.pendingBanner}>
              <span style={{ fontSize: "1.2rem" }}>⚠️</span>
              <span>
                <strong>
                  {stats.pending} pending appointment
                  {stats.pending > 1 ? "s" : ""}
                </strong>{" "}
                — call cut early. Customer details were partially collected and
                saved. Follow up to complete booking.
              </span>
            </div>
          )}
          <div style={s.tableHeader}>
            <div style={s.tableTitle}>📋 Appointments</div>
            <div style={s.filterBar}>
              {["all", "pending", "completed"].map((f) => (
                <button
                  key={f}
                  style={{
                    ...s.filterBtn,
                    ...(statusFilter === f ? s.filterBtnActive : {}),
                  }}
                  onClick={() => setStatusFilter(f)}
                >
                  {f === "all"
                    ? "All"
                    : f === "pending"
                      ? "⏳ Pending"
                      : "✓ Completed"}
                </button>
              ))}
              <input
                style={s.searchInput}
                type="text"
                placeholder="🔍 Search customer..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
              />
            </div>
          </div>

          {loading ? (
            <div style={s.loading}>Loading appointments...</div>
          ) : error ? (
            <div style={s.loading}>
              ⚠️ Failed to load. Is the backend running?
            </div>
          ) : filtered.length === 0 ? (
            <div style={s.emptyState}>
              <div style={{ fontSize: "3rem", marginBottom: "12px" }}>📭</div>
              <p>No appointments found.</p>
            </div>
          ) : (
            <table style={s.table}>
              <thead>
                <tr>
                  {[
                    "ID",
                    "Customer",
                    "Phone",
                    "Vehicle",
                    "Problem",
                    "Date",
                    "Time",
                    "Status",
                    "Action",
                  ].map((h) => (
                    <th key={h} style={s.th}>
                      {h}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {filtered.map((a) => {
                  const isPending = a.status === "pending";
                  const isToday = a.appointment_date === today;
                  const tdStyle = {
                    ...s.td,
                    background: isPending
                      ? "rgba(245,158,11,0.04)"
                      : isToday
                        ? "rgba(16,185,129,0.04)"
                        : undefined,
                  };
                  const trStyle = isPending ? s.pendingRowAccent : {};
                  return (
                    <tr key={a.id} style={trStyle}>
                      <td style={tdStyle}>
                        <span style={s.idBadge}>{a.id}</span>
                      </td>
                      <td style={tdStyle}>
                        <strong>{displayField(a.customer_name)}</strong>
                        <br />
                        <small style={{ color: "#64748b" }}>
                          {displayField(a.email)}
                        </small>
                      </td>
                      <td style={tdStyle}>{displayField(a.phone)}</td>
                      <td style={tdStyle}>
                        {displayField(a.vehicle_year)}{" "}
                        {displayField(a.vehicle_make) !== "—"
                          ? displayField(a.vehicle_make)
                          : ""}{" "}
                        {displayField(a.vehicle_model) !== "—"
                          ? displayField(a.vehicle_model)
                          : ""}
                      </td>
                      <td
                        style={{
                          ...tdStyle,
                          maxWidth: "200px",
                          whiteSpace: "nowrap",
                          overflow: "hidden",
                          textOverflow: "ellipsis",
                        }}
                        title={a.problem_description}
                      >
                        {displayField(a.problem_description)}
                      </td>
                      <td style={tdStyle}>{formatDate(a.appointment_date)}</td>
                      <td style={tdStyle}>
                        {a.appointment_time && a.appointment_time !== "TBD" ? (
                          <span style={s.timeBadge}>{a.appointment_time}</span>
                        ) : (
                          "—"
                        )}
                      </td>
                      <td style={tdStyle}>
                        <span
                          style={
                            a.status === "completed"
                              ? s.statusCompleted
                              : s.statusPending
                          }
                        >
                          {a.status === "completed"
                            ? "✓ Completed"
                            : "⏳ Pending"}
                        </span>
                      </td>
                      <td style={tdStyle}>
                        <button
                          style={s.btnDelete}
                          onClick={() => deleteAppt(a.id)}
                        >
                          ✕ Cancel
                        </button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          )}
        </div>
      </main>
    </div>
  );
}
