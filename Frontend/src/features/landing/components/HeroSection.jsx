import React from "react";
import { ArrowRight, ShieldCheck, Sparkles } from "lucide-react";

export default function HeroSection({
  theme,
  isDarkMode,
  onOpenSignIn,
  onOpenSignUp,
  intelligenceCards,
}) {
  return (
    <section className="grid items-start gap-12 lg:grid-cols-[1.08fr_0.92fr] lg:gap-12 xl:items-start">
      <div className="max-w-3xl pt-2">
        <div
          className={`mb-5 inline-flex items-center gap-2 rounded-full px-4 py-2 text-sm font-semibold backdrop-blur ${theme.heroKicker}`}
        >
          <Sparkles
            size={16}
            className={isDarkMode ? "text-cyan-300" : "text-cyan-600"}
          />
          AI-driven marine intelligence for India
        </div>

        <h2
          className={`font-display text-5xl font-semibold leading-[1.02] tracking-tight sm:text-6xl lg:text-[4.6rem] ${theme.heroTitle}`}
        >
          Turn fragmented marine data into one living decision layer.
        </h2>

        <p className={`mt-6 max-w-2xl text-lg leading-8 ${theme.heroText}`}>
          AquaLink brings oceanographic, fisheries, biodiversity, and eDNA
          workflows into a single platform so researchers and policymakers
          can identify species, detect anomalies, and act on ecosystem
          signals in real time.
        </p>

        <div className="mt-8 flex flex-col gap-4 sm:flex-row sm:flex-wrap sm:items-center">
          <button
            type="button"
            onClick={onOpenSignUp}
            className={`inline-flex items-center justify-center gap-2 rounded-full px-6 py-3.5 text-sm font-semibold transition-all ${theme.heroPrimary}`}
          >
            Get started <ArrowRight size={16} />
          </button>
          <button
            type="button"
            onClick={onOpenSignIn}
            className={`inline-flex items-center justify-center gap-2 rounded-full px-6 py-3.5 text-sm font-semibold transition-all ${theme.heroSecondary}`}
          >
            Sign in to workspace
          </button>
        </div>
      </div>

      <div className="relative">
        <div
          className={`absolute inset-0 rounded-[2rem] blur-3xl ${
            isDarkMode ? "bg-cyan-400/15" : "bg-cyan-200/30"
          }`}
        />
        <div
          className={`relative overflow-hidden rounded-[2rem] p-6 backdrop-blur-xl sm:p-8 ${theme.liveShell}`}
        >
          <div className="mb-6 flex items-center justify-between">
            <div>
              <p
                className={`text-xs font-semibold uppercase tracking-[0.35em] ${theme.cardLabel}`}
              >
                Live intelligence stack
              </p>
              <h3
                className={`mt-2 text-2xl font-semibold tracking-tight ${theme.liveTitle}`}
              >
                One platform, multiple marine signals
              </h3>
            </div>
            <div
              className={`rounded-full px-3 py-1 text-xs font-semibold ${theme.liveBadge}`}
            >
              Online
            </div>
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <div
              className={`rounded-3xl p-5 sm:col-span-2 ${theme.livePanel}`}
            >
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-cyan-100/80">
                    Ecosystem watch
                  </p>
                  <p className="mt-2 text-2xl font-semibold">
                    Species, climate, and biodiversity in one view
                  </p>
                </div>
                <div className="rounded-2xl bg-white/10 p-3 text-cyan-300">
                  <ShieldCheck size={24} />
                </div>
              </div>
              <div className="mt-5 grid grid-cols-3 gap-3 text-sm">
                {["Species AI", "Ocean anomalies", "eDNA insights"].map(
                  (tag) => (
                    <div
                      key={tag}
                      className={`rounded-2xl px-3 py-2 text-center ${theme.liveTag}`}
                    >
                      {tag}
                    </div>
                  ),
                )}
              </div>
            </div>

            {intelligenceCards.map((card) => (
              <div
                key={card.title}
                className={`min-h-[220px] rounded-3xl p-5 ${theme.cardShell}`}
              >
                <div
                  className={`mb-4 inline-flex rounded-2xl p-3 ${
                    isDarkMode
                      ? "bg-cyan-400/10 text-cyan-200"
                      : "bg-cyan-50 text-cyan-700"
                  }`}
                >
                  <card.icon size={20} />
                </div>
                <h4 className="text-lg font-semibold text-inherit">
                  {card.title}
                </h4>
                <p className={`mt-2 text-sm leading-6 ${theme.cardText}`}>
                  {card.text}
                </p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}
