import { gql } from "@apollo/client";
import { useMutation } from "@apollo/client/react";
import { useState } from "react";

const CREATE_TODO = gql`
  mutation WebCreateTodo($input: WebCreateTodoInput!) {
    webCreateTodo(input: $input) {
      id
      title
      priority
      displayStatus
    }
  }
`;

interface Props {
  onCreated: () => void;
}

export default function AddTodo({ onCreated }: Props) {
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [priority, setPriority] = useState("medium");
  const [createTodo, { loading }] = useMutation(CREATE_TODO);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!title.trim()) return;
    await createTodo({ variables: { input: { title, description: description || null, priority } } });
    setTitle("");
    setDescription("");
    setPriority("medium");
    onCreated();
  };

  return (
    <form className="add-todo-form" onSubmit={handleSubmit}>
      <input
        id="todo-title-input"
        className="input"
        placeholder="What needs to be done?"
        value={title}
        onChange={(e) => setTitle(e.target.value)}
        required
      />
      <input
        id="todo-desc-input"
        className="input"
        placeholder="Description (optional)"
        value={description}
        onChange={(e) => setDescription(e.target.value)}
      />
      <select
        id="todo-priority-select"
        className="select"
        value={priority}
        onChange={(e) => setPriority(e.target.value)}
      >
        <option value="high">🔴 High</option>
        <option value="medium">🟡 Medium</option>
        <option value="low">🟢 Low</option>
      </select>
      <button id="add-todo-btn" className="btn btn-primary" type="submit" disabled={loading}>
        {loading ? "Adding…" : "+ Add Todo"}
      </button>
    </form>
  );
}
