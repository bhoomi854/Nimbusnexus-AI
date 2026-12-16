export default function ErrorMessage({ q }) {
  return (
    <p role="alert">
      {q.error} <button onClick={q.retry}>Retry</button>
    </p>
  );
}
