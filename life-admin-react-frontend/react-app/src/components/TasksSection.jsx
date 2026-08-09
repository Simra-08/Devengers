import TaskCard from "./TaskCard.jsx";

export default function TasksSection({ dashboard, onRefresh, onChanged }) {
  const allTasks = dashboard
    ? [...dashboard.today, ...dashboard.upcoming, ...dashboard.overdue, ...dashboard.no_date]
    : [];

  return (
    <section className="tasks-section">
      <div className="section-header">
        <h2>Tasks</h2>
        <button className="refresh-button" onClick={onRefresh}>
          ↻ Refresh
        </button>
      </div>

      {allTasks.length === 0 && (
        <div className="empty-state">
          <h3>No active tasks.</h3>
          <p>Upload a document to create a new task.</p>
        </div>
      )}

      {allTasks.length > 0 && (
        <div className="task-grid">
          {allTasks.map((task) => (
            <TaskCard key={task.id} task={task} onChanged={onChanged} />
          ))}
        </div>
      )}
    </section>
  );
}
