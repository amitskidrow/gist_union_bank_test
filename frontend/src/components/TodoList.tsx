import { gql } from "@apollo/client";
import { useQuery, useMutation } from "@apollo/client/react";
import { useEffect } from "react";
import TodoItem from "./TodoItem";

const GET_TODOS = gql`
  query GetWebTodos($completed: Boolean) {
    webTodos(completed: $completed) {
      id
      title
      description
      completed
      priority
      displayStatus
      priorityLabel
      createdAt
    }
  }
`;

const UPDATE_TODO = gql`
  mutation UpdateTodo($input: WebUpdateTodoInput!) {
    webUpdateTodo(input: $input) {
      id
      completed
      displayStatus
    }
  }
`;

const DELETE_TODO = gql`
  mutation DeleteTodo($id: String!) {
    webDeleteTodo(id: $id)
  }
`;

interface Props {
  filter: "all" | "active" | "completed";
  refreshKey: number;
}

export default function TodoList({ filter, refreshKey }: Props) {
  const completedFilter = filter === "all" ? undefined : filter === "completed";
  
  const { data, loading, error, refetch } = useQuery(GET_TODOS, {
    variables: { completed: completedFilter },
  });

  const [updateTodo] = useMutation(UPDATE_TODO, { onCompleted: () => refetch() });
  const [deleteTodo] = useMutation(DELETE_TODO, { onCompleted: () => refetch() });

  // Refetch when a new todo is added (refreshKey bumped by parent)
  useEffect(() => {
    if (refreshKey > 0) refetch();
  }, [refreshKey]); // eslint-disable-line react-hooks/exhaustive-deps

  if (loading) return <div className="loading-state">Loading todos via <span className="badge">BFF GraphQL → :8002/graphql</span></div>;
  if (error) return <div className="error-state">⚠️ BFF GraphQL error: {error.message}</div>;

  const todos = data?.webTodos ?? [];

  if (todos.length === 0) {
    return <div className="empty-state">No todos here. Add one above! ✨</div>;
  }

  return (
    <div className="todo-list">
      {todos.map((todo: any) => (
        <TodoItem
          key={todo.id}
          todo={todo}
          onToggle={() =>
            updateTodo({ variables: { input: { id: todo.id, completed: !todo.completed } } })
          }
          onDelete={() => deleteTodo({ variables: { id: todo.id } })}
        />
      ))}
    </div>
  );
}
