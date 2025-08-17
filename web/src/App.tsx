import { BrowserRouter, Routes, Route, Link, Navigate } from "react-router-dom";
import Home from "./pages/Home";
import Login from "./pages/Login";
import Register from "./pages/Register";
import VerifyEmail from "./pages/VerifyEmail";
import ForgotPassword from "./pages/ForgotPassword";
import ResetPassword from "./pages/ResetPassword";
import TruckerKyc from "./pages/TruckerKyc";
import AdminReviews from "./pages/AdminReviews";
import NotFound from "./pages/NotFound";
import Verify from "./pages/Verify";
import "./App.css";

export default function App() {
  return (
    <BrowserRouter>
      <header className="p-4 border-b flex gap-4 bg-white">
        <Link to="/" className="text-green-700 font-bold">Muzigo</Link>
        <nav className="ml-auto flex gap-4">
          <Link to="/about" className="hover:text-orange-600">About</Link>
          <Link to="/contact" className="hover:text-orange-600">Contact</Link>
          <Link to="/auth/login" className="hover:text-orange-600">Login</Link>
          <Link to="/auth/register" className="bg-green-600 text-white px-3 py-1 rounded">Register</Link>
        </nav>
      </header>
      <main className="p-6">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/auth/login" element={<Login />} />
          <Route path="/auth/register" element={<Register />} />
          <Route path="/auth/verify-email" element={<VerifyEmail />} />
          <Route path="/auth/forgot" element={<ForgotPassword />} />
          <Route path="/auth/reset" element={<ResetPassword />} />
          <Route path="/auth/verify" element={<Verify />} />
          <Route path="/t/kyc" element={<TruckerKyc />} />
          <Route path="/a/reviews" element={<AdminReviews />} />
          <Route path="/about" element={<div>About page</div>} />
          <Route path="/contact" element={<div>Contact page</div>} />
          <Route path="/404" element={<NotFound />} />
          <Route path="*" element={<Navigate to="/404" replace />} />
        </Routes>
      </main>
    </BrowserRouter>
  );
}
