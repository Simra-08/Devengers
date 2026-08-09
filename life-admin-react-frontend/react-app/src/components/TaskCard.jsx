import SpotlightCard from "../reactbits/SpotlightCard.jsx";
import { completeTask } from "../api.js";

const STATUS_LABEL = {
  Today: "🔴 Today",
  Upcoming: "🟠 Upcoming",
  Overdue: "⚠️ Overdue"
};

export default function TaskCard({ task, onChanged }) {
  const priority = (task.priority || "Medium").toLowerCase();
  const stampClass = `stamp stamp-${priority}`;

  async function handleComplete() {
    try {
      await completeTask(task.id);
      await onChanged();
    } catch (error) {
      console.error(error);
      alert("Unable to mark task as completed.");
    }
  }

  return (
    <SpotlightCard className="task-card" spotlightColor="rgba(201, 129, 43, 0.18)">
      <div className="task-top">
        <div className="task-title">{task.task || "Untitled Task"}</div>
        <span className={stampClass}>{(task.priority || "Medium").toUpperCase()}</span>
      </div>

      <div className="task-description">
        {task.description || "No description available."}
      </div>

      <div className="task-info">
        <span>📅 {task.deadline || task.date || "No deadline"}</span>
        <span>📍 {task.location || "No location"}</span>
        <span>🏷️ {task.category || "General"}</span>
        {task.amount && <span>💰 {task.amount}</span>}
        <span>{STATUS_LABEL[task.status] || "📌 No deadline"}</span>
      </div>

      <div className="task-actions">
        <button className="complete-button" onClick={handleComplete}>
          ✓ Mark Done
        </button>
      </div>
    </SpotlightCard>
  );
}
