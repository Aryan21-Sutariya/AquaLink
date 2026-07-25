import React, { useEffect, useState } from "react";
import {
  AlertCircle,
  Eye,
  EyeOff,
  LockKeyhole,
  Mail,
  Sparkles,
  Waves,
  CheckCircle2,
} from "lucide-react";

export default function AuthModal({
  isOpen,
  mode,
  onModeChange,
  onClose,
  onSubmit,
  loading,
  error,
  notice,
  isConfigured,
}) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);

  useEffect(() => {
    if (!isOpen) {
      setPassword("");
      setShowPassword(false);
    }
  }, [isOpen]);

  if (!isOpen) {
    return null;
  }

  const activeMode = mode === "sign-up" ? "sign-up" : "sign-in";
  const isSignUp = activeMode === "sign-up";

  const handleSubmit = (event) => {
    event.preventDefault();
    onSubmit({ email, password, mode: activeMode });
  };

  return (
    <div className="fixed inset-0 z-[100] flex items-center justify-center px-4 py-8">
      <button
        type="button"
        aria-label="Close dialog"
        className="absolute inset-0 cursor-default bg-[#06111d]/80 backdrop-blur-sm"
        onClick={onClose}
      />

      <div className="relative z-10 grid w-full max-w-5xl overflow-hidden rounded-[2rem] border border-white/60 bg-white shadow-[0_24px_120px_rgba(6,16,29,0.28)] lg:grid-cols-[0.92fr_1.08fr]">
        <div className="relative hidden overflow-hidden bg-[#05253d] px-10 py-12 text-white lg:block">
          <div className="absolute inset-0 bg-[radial-gradient(circle_at_top_left,_rgba(45,212,191,0.25),_transparent_34%),radial-gradient(circle_at_bottom_right,_rgba(56,189,248,0.18),_transparent_38%)]" />
          <div className="absolute -right-8 top-8 h-40 w-40 rounded-full bg-cyan-400/10 blur-3xl" />
          <div className="absolute -bottom-10 left-0 h-56 w-56 rounded-full bg-emerald-400/10 blur-3xl" />

          <div className="relative flex h-full flex-col justify-between gap-10">
            <div>
              <div className="mb-8 flex items-center gap-3">
                <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-white/10 text-cyan-300">
                  <Waves size={24} />
                </div>
                <div>
                  <p className="text-sm uppercase tracking-[0.35em] text-cyan-200/80">
                    AquaLink Nexus
                  </p>
                  <h2 className="text-2xl font-semibold">
                    Marine intelligence, unified
                  </h2>
                </div>
              </div>

              <p className="max-w-md text-base leading-7 text-slate-200/90">
                Sign in to move from raw ocean data to live ecosystem
                intelligence, species inference, and policy-ready reporting in
                one workspace.
              </p>
            </div>

            <div className="grid gap-4 text-sm text-slate-200/90">
              {[
                "FAIR-ready data workflows for oceanographic, fisheries, and biodiversity teams.",
                "AI species identification with real-time model feedback and confidence scoring.",
                "Email and password access for the platform workspace.",
              ].map((item) => (
                <div
                  key={item}
                  className="flex items-start gap-3 rounded-2xl border border-white/10 bg-white/5 px-4 py-4"
                >
                  <div className="mt-0.5 rounded-full bg-cyan-400/15 p-1 text-cyan-300">
                    <CheckCircle2 size={14} />
                  </div>
                  <p>{item}</p>
                </div>
              ))}
            </div>

            <div className="rounded-3xl border border-white/10 bg-white/5 px-5 py-4">
              <p className="mb-2 text-xs uppercase tracking-[0.35em] text-cyan-200/70">
                Platform focus
              </p>
              <p className="text-sm leading-6 text-slate-100/90">
                Designed for Indian marine research programs that need speed,
                traceability, and a strong public-facing experience.
              </p>
            </div>
          </div>
        </div>

        <div className="relative bg-[#f7fbfd] px-6 py-7 sm:px-8 sm:py-8">
          <button
            type="button"
            onClick={onClose}
            className="absolute right-5 top-5 rounded-full p-2 text-slate-500 transition-colors hover:bg-slate-200 hover:text-slate-800"
            aria-label="Close"
          >
            <span className="text-lg leading-none">&times;</span>
          </button>

          <div className="mb-6 max-w-md">
            <p className="mb-2 inline-flex items-center gap-2 rounded-full bg-cyan-50 px-3 py-1 text-xs font-semibold uppercase tracking-[0.35em] text-cyan-700">
              <Sparkles size={12} /> Access AquaLink
            </p>
            <h3 className="text-3xl font-semibold tracking-tight text-slate-900">
              {isSignUp ? "Create your account" : "Welcome back"}
            </h3>
            <p className="mt-3 text-sm leading-6 text-slate-600">
              {isSignUp
                ? "Create an account to explore the full platform with email and password access."
                : "Use your email and password to continue into the marine analytics workspace."}
            </p>
          </div>

          <div className="mb-5 grid grid-cols-2 rounded-2xl bg-slate-100 p-1 text-sm font-medium">
            <button
              type="button"
              onClick={() => onModeChange("sign-in")}
              className={`rounded-xl px-4 py-2 transition-all ${
                activeMode === "sign-in"
                  ? "bg-white text-cyan-700 shadow-sm"
                  : "text-slate-500 hover:text-slate-800"
              }`}
            >
              Sign in
            </button>
            <button
              type="button"
              onClick={() => onModeChange("sign-up")}
              className={`rounded-xl px-4 py-2 transition-all ${
                activeMode === "sign-up"
                  ? "bg-white text-cyan-700 shadow-sm"
                  : "text-slate-500 hover:text-slate-800"
              }`}
            >
              Sign up
            </button>
          </div>

          {!isConfigured && (
            <div className="mb-5 rounded-2xl border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-800">
              Access configuration is not connected yet. Add Vite env variables
              for the project URL and anon key, then reload the app.
            </div>
          )}

          {error && (
            <div className="mb-5 flex items-start gap-3 rounded-2xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
              <AlertCircle size={16} className="mt-0.5 shrink-0" />
              <span>{error}</span>
            </div>
          )}

          {notice && (
            <div className="mb-5 flex items-start gap-3 rounded-2xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-700">
              <CheckCircle2 size={16} className="mt-0.5 shrink-0" />
              <span>{notice}</span>
            </div>
          )}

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
                  placeholder="Create a strong password"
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
              {loading
                ? "Please wait..."
                : isSignUp
                  ? "Create account"
                  : "Sign in"}
            </button>
          </form>

          <div className="mt-4 text-center text-xs leading-5 text-slate-500">
            {isSignUp ? (
              <>
                By creating an account you agree to the platform workflow. If
                email verification is enabled, check your inbox after sign-up.
              </>
            ) : (
              <>
                Need a new account? Switch to{" "}
                <button
                  type="button"
                  onClick={() => onModeChange("sign-up")}
                  className="font-semibold text-cyan-700 hover:underline"
                >
                  Sign up
                </button>
                .
              </>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
