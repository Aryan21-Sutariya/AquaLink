import React from "react";
import { AlertCircle, CheckCircle2 } from "lucide-react";
import AuthSidebar from "./components/AuthSidebar";
import AuthHeader from "./components/AuthHeader";
import LoginForm from "./components/LoginForm";
import SignUpForm from "./components/SignUpForm";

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
  if (!isOpen) {
    return null;
  }

  const activeMode = mode === "sign-up" ? "sign-up" : "sign-in";
  const isSignUp = activeMode === "sign-up";

  return (
    <div className="fixed inset-0 z-[100] flex items-center justify-center px-4 py-8">
      <button
        type="button"
        aria-label="Close dialog"
        className="absolute inset-0 cursor-default bg-[#06111d]/80 backdrop-blur-sm"
        onClick={onClose}
      />

      <div className="relative z-10 grid w-full max-w-5xl overflow-hidden rounded-[2rem] border border-white/60 bg-white shadow-[0_24px_120px_rgba(6,16,29,0.28)] lg:grid-cols-[0.92fr_1.08fr]">
        <AuthSidebar />

        <div className="relative bg-[#f7fbfd] px-6 py-7 sm:px-8 sm:py-8">
          <button
            type="button"
            onClick={onClose}
            className="absolute right-5 top-5 rounded-full p-2 text-slate-500 transition-colors hover:bg-slate-200 hover:text-slate-800"
            aria-label="Close"
          >
            <span className="text-lg leading-none">&times;</span>
          </button>

          <AuthHeader
            isSignUp={isSignUp}
            activeMode={activeMode}
            onModeChange={onModeChange}
          />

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

          {isSignUp ? (
            <SignUpForm
              onSubmit={onSubmit}
              loading={loading}
              isConfigured={isConfigured}
              onModeChange={onModeChange}
            />
          ) : (
            <LoginForm
              onSubmit={onSubmit}
              loading={loading}
              isConfigured={isConfigured}
              onModeChange={onModeChange}
            />
          )}
        </div>
      </div>
    </div>
  );
}
