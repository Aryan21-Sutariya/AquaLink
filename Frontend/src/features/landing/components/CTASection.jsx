import React from "react";
import { ArrowRight } from "lucide-react";

export default function CTASection({ theme, onOpenSignIn, onOpenSignUp }) {
  return (
    <section
      className={`mt-16 rounded-[2rem] px-6 py-8 sm:px-8 lg:px-10 ${theme.ctaSurface}`}
    >
      <div className="grid gap-8 lg:grid-cols-[1.05fr_0.95fr] lg:items-center">
        <div>
          <p className="text-sm font-semibold uppercase tracking-[0.35em] text-cyan-200/80">
            Ready to explore
          </p>
          <h3 className="mt-3 text-3xl font-semibold tracking-tight">
            Open the platform and start analyzing marine intelligence.
          </h3>
          <p className="mt-4 max-w-2xl text-sm leading-7 text-slate-200">
            Create your account or sign in to access the dashboard, dataset
            search, AI species identification, spatial mapping, and
            cross-module analytics.
          </p>
        </div>
        <div className="flex flex-col gap-3 sm:flex-row lg:justify-end">
          <button
            type="button"
            onClick={onOpenSignIn}
            className={`inline-flex items-center justify-center gap-2 rounded-full px-6 py-3.5 text-sm font-semibold transition-all sm:min-w-[148px] ${theme.ctaSecondary}`}
          >
            Sign in
          </button>
          <button
            type="button"
            onClick={onOpenSignUp}
            className={`inline-flex items-center justify-center gap-2 rounded-full px-6 py-3.5 text-sm font-semibold transition-all sm:min-w-[180px] ${theme.ctaPrimary}`}
          >
            Create account <ArrowRight size={16} />
          </button>
        </div>
      </div>
    </section>
  );
}
