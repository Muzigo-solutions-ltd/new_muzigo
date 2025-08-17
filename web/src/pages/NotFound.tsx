import { Link } from "react-router-dom";

export default function NotFound() {
  return (
    <div>
      <h1 className="text-2xl font-bold">404 - Not Found</h1>
      <p className="mt-2">The page you requested does not exist.</p>
      <Link to="/" className="underline">Go Home</Link>
    </div>
  );
} 