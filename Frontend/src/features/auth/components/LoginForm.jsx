import React, { useState } from "react";
import { Eye, EyeOff, LockKeyhole, Mail } from "lucide-react";

export default function LoginForm({ onSubmit, loading, isConfigured, isSignUp, onModeChange }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);

  const handleSubmit = (event) => {
    event.preventDefault();
    onSubmit({ email, password, mode: "sign-in" });
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <label className="block">
        <span className="mb-2 block text-sm font-medium text-slate-700">
          Email
        </span>
        <div className="flex items-center gap-3 rounded-2xl border border-slate-200 bg-white px-4 py-3 shadow-sm focus-within:border-cyan-400 focus-within:ring-2 focus-within:ring-cyan-100">
          <Mail size={16} className="text-slate-400" />
          <input
            type="email"
            value={email}
            onChange={(event) => setEmail(event.target.value)}
            placeholder="you@example.com"
            className="w-full bg-transparent text-sm text-slate-900 outline-none placeholder:text-slate-400"
            required
          />
        </div>
      </label>

      <label className="block">
        <span className="mb-2 block text-sm font-medium text-slate-700">
          Password
        </span>
        <div className="flex items-center gap-3 rounded-2xl border border-slate-200 bg-white px-4 py-3 shadow-sm focus-within:border-cyan-400 focus-within:ring-2 focus-within:ring-cyan-100">
          <LockKeyhole size={16} className="text-slate-400" />
          <input
            type={showPassword ? "text" : "password"}
            value={password}
            onChange={(event) => setPassword(event.target.value)}
            placeholder="Enter your password"
            className="w-full bg-transparent text-sm text-slate-900 outline-none placeholder:text-slate-400"
            required
          />
          <button
            type="button"
            onClick={() => setShowPassword((value) => !value)}
            className="rounded-full p-1.5 text-slate-400 transition-colors hover:bg-slate-100 hover:text-slate-700"
            aria-label={showPassword ? "Hide password" : "Show password"}
          >
            {showPassword ? <EyeOff size={16} /> : <Eye size={16} />}
          </button>
        </div>
      </label>

      <button
        type="submit"
        disabled={loading || !isConfigured}
        className="mt-2 inline-flex w-full items-center justify-center gap-2 rounded-2xl bg-gradient-to-r from-cyan-500 to-teal-500 px-5 py-3.5 text-sm font-semibold text-white shadow-[0_18px_45px_rgba(14,165,233,0.24)] transition-all hover:-translate-y-0.5 hover:shadow-[0_20px_50px_rgba(20,184,166,0.28)] disabled:cursor-not-allowed disabled:opacity-60 disabled:hover:translate-y-0"
      >
        {loading ? "Please wait..." : "Sign in"}
      </button>

      <div className="mt-4 text-center text-xs leading-5 text-slate-500">
        Need a new account? Switch to{" "}
        <button
          type="button"
          onClick={() => onModeChange("sign-up")}
          className="font-semibold text-cyan-700 hover:underline"
        >
          Sign up
        </button>
        .
      </div>
    </form>
  );
}
