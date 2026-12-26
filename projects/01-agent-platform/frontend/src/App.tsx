function App() {
  return (
    <main className="shell">
      <header className="topbar">
        <div className="brand-mark">A</div>

        <div>
          <strong>Agent Platform</strong>
          <span className="environment">LOCAL DEVELOPMENT</span>
        </div>
      </header>

      <section className="hero">
        <p className="eyebrow">MVP1 · FOUNDATION</p>

        <h1>
          Governed agents.
          <br />
          One platform.
        </h1>

        <p className="description">
          Create reusable agents, publish governed versions,
          invoke them from developer tools, and inspect every execution.
        </p>

        <div className="status">
          <span className="status-dot" />
          Portal is running
        </div>
      </section>

      <section className="cards">
        <article className="card">
          <span>01</span>
          <h2>Agent Studio</h2>
          <p>Define agent behavior, hooks and capabilities.</p>
          <small>FOUNDATION PHASE</small>
        </article>

        <article className="card">
          <span>02</span>
          <h2>Agent Registry</h2>
          <p>Publish and discover approved agent versions.</p>
          <small>FOUNDATION PHASE</small>
        </article>

        <article className="card">
          <span>03</span>
          <h2>Observability</h2>
          <p>Inspect executions, traces and tool activity.</p>
          <small>FOUNDATION PHASE</small>
        </article>
      </section>

      <footer>agent-platform · local environment</footer>
    </main>
  );
}

export default App;
