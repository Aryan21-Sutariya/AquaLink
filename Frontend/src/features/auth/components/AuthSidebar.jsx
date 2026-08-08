import React from "react";
import { CheckCircle2, Waves } from "lucide-react";

export default function AuthSidebar() {
  return (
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
  );
}
