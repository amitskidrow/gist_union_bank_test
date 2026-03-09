import { useEffect, useState } from "react";
import bffClient from "../api/bffClient";

interface DashboardData {
  todos: Array<{
    id: string;
    title: string;
    completed: boolean;
    priority: string;
    priority_label: string;
    display_status: string;
  }>;
  stats: {
    total: number;
    completed: number;
    pending: number;
    high_priority: number;
    completion_rate: number;
  };
  data_sources: {
    todos: string;
    stats: string;
    aggregated_by: string;
  };
}

export default function Dashboard() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchDashboard = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await bffClient.get("/bff/dashboard");
      setData(res.data);
    } catch (e: any) {
      setError(e.message || "Failed to fetch dashboard");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchDashboard(); }, []);

  if (loading) return (
    <div className="loading-state">
      Loading dashboard via <span className="badge">BFF REST → :8002/bff/dashboard</span>
      <p className="loading-sub">BFF fans out to REST :8000 + GraphQL :8001 in parallel</p>
    </div>
  );
  if (error) return <div className="error-state">⚠️ {error}</div>;
  if (!data) return null;

  return (
    <div className="dashboard">
      {/* BFF Aggregation explanation banner */}
      <div className="bff-banner">
        <div className="bff-banner-icon">⚡</div>
        <div>
          <h3>Single BFF Call — Dual Source Aggregation</h3>
          <p>This dashboard loaded via <strong>one request</strong> to the BFF at <code>/bff/dashboard</code>.
             The BFF fanned out in parallel to:</p>
          <div className="source-chips">
            <span className="chip chip-rest">REST :8000 → todo list</span>
            <span className="chip chip-gql">GraphQL :8001 → stats query</span>
          </div>
        </div>
      </div>

      {/* Stats cards */}
      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-value">{data.stats.total}</div>
          <div className="stat-label">Total Todos</div>
        </div>
        <div className="stat-card stat-card--green">
          <div className="stat-value">{data.stats.completed}</div>
          <div className="stat-label">Completed</div>
        </div>
        <div className="stat-card stat-card--amber">
          <div className="stat-value">{data.stats.pending}</div>
          <div className="stat-label">Pending</div>
        </div>
        <div className="stat-card stat-card--red">
          <div className="stat-value">{data.stats.high_priority}</div>
          <div className="stat-label">High Priority</div>
        </div>
        <div className="stat-card stat-card--purple">
          <div className="stat-value">{data.stats.completion_rate}%</div>
          <div className="stat-label">Completion Rate</div>
        </div>
      </div>

      {/* Data sources (transparency) */}
      <div className="data-sources">
        <h4>📡 Data Sources (BFF Transparency)</h4>
        <div className="source-table">
          <div className="source-row">
            <span className="source-key">Todos list</span>
            <code>{data.data_sources.todos}</code>
          </div>
          <div className="source-row">
            <span className="source-key">Stats</span>
            <code>{data.data_sources.stats}</code>
          </div>
          <div className="source-row source-row--highlight">
            <span className="source-key">Aggregated by</span>
            <code>{data.data_sources.aggregated_by}</code>
          </div>
        </div>
      </div>

      {/* Todo list from dashboard */}
      <div className="dashboard-todos">
        <h4>All Todos <span className="badge">from BFF REST fan-out</span></h4>
        <div className="mini-todo-list">
          {data.todos.map((t) => (
            <div key={t.id} className={`mini-todo priority-${t.priority} ${t.completed ? "completed" : ""}`}>
              <span className="mini-todo-check">{t.completed ? "✓" : "○"}</span>
              <span className="mini-todo-title">{t.title}</span>
              <span className="badge">{t.priority_label}</span>
              <span className={`status-badge status-${t.display_status.toLowerCase().replace(" ", "-")}`}>
                {t.display_status}
              </span>
            </div>
          ))}
        </div>
      </div>

      <button id="refresh-dashboard-btn" className="btn btn-secondary" onClick={fetchDashboard}>
        ↻ Refresh Dashboard
      </button>
    </div>
  );
}
