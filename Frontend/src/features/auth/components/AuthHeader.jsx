import React from "react";
import { Sparkles } from "lucide-react";

export default function AuthHeader({ isSignUp, activeMode, onModeChange }) {
  return (
    <>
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
    </>
  );
}
