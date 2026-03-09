interface Props {
  todo: {
    id: string;
    title: string;
    description?: string;
    completed: boolean;
    priority: string;
    displayStatus: string;
    priorityLabel: string;
    createdAt: string;
  };
  onToggle: () => void;
  onDelete: () => void;
}

export default function TodoItem({ todo, onToggle, onDelete }: Props) {
  return (
    <div className={`todo-item priority-${todo.priority} ${todo.completed ? "completed" : ""}`}>
      <div className="todo-item-left">
        <button
          id={`toggle-${todo.id}`}
          className={`checkbox ${todo.completed ? "checked" : ""}`}
          onClick={onToggle}
          aria-label={todo.completed ? "Mark incomplete" : "Mark complete"}
        >
          {todo.completed && "✓"}
        </button>
        <div className="todo-content">
          <p className="todo-title">{todo.title}</p>
          {todo.description && <p className="todo-desc">{todo.description}</p>}
          <div className="todo-meta">
            <span className="badge">{todo.priorityLabel}</span>
            <span className={`status-badge status-${todo.displayStatus.toLowerCase().replace(" ", "-")}`}>
              {todo.displayStatus}
            </span>
          </div>
        </div>
      </div>
      <button
        id={`delete-${todo.id}`}
        className="btn btn-danger btn-icon"
        onClick={onDelete}
        aria-label="Delete todo"
      >
        ×
      </button>
    </div>
  );
}
