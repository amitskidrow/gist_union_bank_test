import { useState, useCallback } from "react";
import { ApolloProvider } from "@apollo/client/react";
import { apolloClient } from "./api/apolloClient";
import TodoList from "./components/TodoList";
import AddTodo from "./components/AddTodo";
import Dashboard from "./components/Dashboard";

type Tab = "todos" | "dashboard";
type Filter = "all" | "active" | "completed";

export default function App() {
  const [tab, setTab] = useState<Tab>("todos");
  const [filter, setFilter] = useState<Filter>("all");
  const [refreshKey, setRefreshKey] = useState(0);

  const handleCreated = useCallback(() => {
    setRefreshKey((k) => k + 1);
  }, []);

  return (
    <ApolloProvider client={apolloClient}>
      <div className="app">
        {/* Header */}
        <header className="app-header">
          <div className="header-inner">
            <div className="logo">
              <span className="logo-icon">⬡</span>
              <div>
                <h1>BFF Todo</h1>
                <p className="logo-sub">Backend for Frontend — Architecture Demo</p>
              </div>
            </div>
            <div className="arch-pill">
              <span className="arch-pill-dot arch-pill-dot--blue" />
              <span>React → BFF :8002</span>
              <span className="arch-pill-dot arch-pill-dot--green" />
              <span>REST :8000</span>
              <span className="arch-pill-dot arch-pill-dot--purple" />
              <span>GraphQL :8001</span>
            </div>
          </div>
        </header>

        <main className="app-main">
          {/* Tab navigation */}
          <nav className="tab-nav" role="tablist">
            <button
              id="tab-todos"
              role="tab"
              className={`tab-btn ${tab === "todos" ? "active" : ""}`}
              onClick={() => setTab("todos")}
            >
              📋 Todos
              <span className="tab-sub">via BFF GraphQL</span>
            </button>
            <button
              id="tab-dashboard"
              role="tab"
              className={`tab-btn ${tab === "dashboard" ? "active" : ""}`}
              onClick={() => setTab("dashboard")}
            >
              📊 Dashboard
              <span className="tab-sub">BFF fan-out (REST + GraphQL)</span>
            </button>
          </nav>

          <div className="tab-content">
            {tab === "todos" && (
              <section className="todos-section">
                {/* Architecture note */}
                <div className="arch-note">
                  <span className="arch-note-icon">🔷</span>
                  <span>All calls go through <strong>BFF :8002</strong> → 
                    Add/Update/Delete uses <code>REST surface (/bff/todos)</code>, 
                    Listing uses <code>GraphQL (/graphql → webTodos)</code>
                  </span>
                </div>

                <AddTodo onCreated={handleCreated} />

                {/* Filter buttons */}
                <div className="filter-bar">
                  {(["all", "active", "completed"] as Filter[]).map((f) => (
                    <button
                      key={f}
                      id={`filter-${f}`}
                      className={`filter-btn ${filter === f ? "active" : ""}`}
                      onClick={() => setFilter(f)}
                    >
                      {f.charAt(0).toUpperCase() + f.slice(1)}
                    </button>
                  ))}
                </div>

                <TodoList filter={filter} refreshKey={refreshKey} />
              </section>
            )}

            {tab === "dashboard" && <Dashboard />}
          </div>
        </main>

        <footer className="app-footer">
          <p>
            <strong>BFF Pattern</strong> — React frontend communicates only with the BFF.
            The BFF aggregates REST + GraphQL microservices, shapes responses per client,
            and shields the frontend from backend complexity.
          </p>
          <p className="footer-ref">
            Ref: <a href="https://www.theserverside.com/tip/How-the-back-ends-for-front-ends-pattern-works" target="_blank" rel="noreferrer">
              The ServerSide — How the BFF pattern works
            </a>
          </p>
        </footer>
      </div>
    </ApolloProvider>
  );
}
