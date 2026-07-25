import React, { useEffect, useState } from "react";
import {
  ArrowRight,
  BrainCircuit,
  CheckCircle2,
  Database,
  Fish,
  Globe2,
  Layers3,
  Leaf,
  Moon,
  Sun,
  ShieldCheck,
  Sparkles,
  Waves,
  Zap,
} from "lucide-react";

const pillars = [
  {
    icon: Database,
    title: "Unified marine data hub",
    copy: "Bring oceanographic, fisheries, biodiversity, and molecular datasets into one searchable workspace.",
  },
  {
    icon: BrainCircuit,
    title: "AI species intelligence",
    copy: "Classify species from images and eDNA with model-backed confidence, metadata, and traceable outputs.",
  },
  {
    icon: Zap,
    title: "Real-time anomaly detection",
    copy: "Surface sudden shifts in temperature, salinity, chlorophyll, and other indicators before they become crises.",
  },
];

const workflowSteps = [
  {
    title: "Ingest once",
    text: "Upload or connect data from labs, surveys, and monitoring systems with FAIR-friendly metadata.",
  },
  {
    title: "Analyze together",
    text: "Cross-reference domains to discover ecosystem patterns, outliers, and conservation signals.",
  },
  {
    title: "Act faster",
    text: "Generate policy-ready insights, dashboards, and reports for researchers and decision makers.",
  },
];

const intelligenceCards = [
  {
    icon: Fish,
    title: "Species identification",
    text: "Automatically score marine organisms from imagery and route them into a searchable species knowledge base.",
  },
  {
    icon: Globe2,
    title: "Spatial context",
    text: "Overlay observations on maps so environmental shifts and biodiversity hotspots are visible at a glance.",
  },
  {
    icon: Layers3,
    title: "Cross-module analysis",
    text: "Connect datasets across modules to reveal relationships that isolated tools miss.",
  },
];

export default function LandingPage({
  onOpenSignIn,
  onOpenSignUp,
  isSupabaseConfigured,
}) {
  const [isDarkMode, setIsDarkMode] = useState(() => {
    if (typeof window === "undefined") {
      return false;
    }

    const storedTheme = window.localStorage.getItem("aqualink-landing-theme");

    if (storedTheme === "dark") {
      return true;
    }

    if (storedTheme === "light") {
      return false;
    }

    return window.matchMedia?.("(prefers-color-scheme: dark)").matches ?? false;
  });

  useEffect(() => {
    window.localStorage.setItem(
      "aqualink-landing-theme",
      isDarkMode ? "dark" : "light",
    );
  }, [isDarkMode]);

  const theme = isDarkMode
    ? {
        root: "bg-[#040D1D] text-[#E6F7FF] selection:bg-cyan-300 selection:text-[#040D1D]",
        backdrop:
          "bg-[radial-gradient(circle_at_top_left,_rgba(34,211,238,0.22),_transparent_28%),radial-gradient(circle_at_85%_15%,_rgba(59,130,246,0.15),_transparent_24%),linear-gradient(180deg,_#071225_0%,_#06101e_55%,_#040D1D_100%)]",
        ambientLeft: "bg-cyan-400/15",
        ambientRight: "bg-sky-500/10",
        grid: "opacity-[0.12] [background-image:linear-gradient(rgba(140,199,255,0.11)_1px,transparent_1px),linear-gradient(90deg,rgba(140,199,255,0.11)_1px,transparent_1px)]",
        header:
          "border-white/10 bg-[#06162b]/82 text-white shadow-[0_18px_60px_rgba(0,0,0,0.35)]",
        brandKicker: "text-cyan-300",
        brandTitle: "text-white",
        navLink: "text-slate-300 hover:bg-white/5 hover:text-cyan-200",
        secondaryButton:
          "border-white/10 bg-white/5 text-slate-200 hover:border-cyan-300/40 hover:text-white",
        primaryButton:
          "bg-cyan-500 text-white shadow-lg shadow-cyan-500/20 hover:-translate-y-0.5 hover:bg-cyan-400",
        toggleButton:
          "border-cyan-300/25 bg-cyan-400/10 text-cyan-100 hover:border-cyan-300/40 hover:bg-cyan-400/15",
        notice: "border-cyan-300/15 bg-cyan-300/10 text-cyan-100",
        pill: "border-cyan-300/20 bg-cyan-300/10 text-cyan-100",
        heroKicker:
          "border-cyan-300/20 bg-white/5 text-cyan-100 shadow-[0_10px_24px_rgba(0,0,0,0.18)]",
        heroTitle: "text-[#F3FBFF]",
        heroText: "text-slate-300",
        heroPrimary:
          "bg-cyan-500 text-white shadow-[0_20px_45px_rgba(34,211,238,0.18)] hover:bg-cyan-400",
        heroSecondary:
          "border-white/10 bg-white/5 text-slate-100 hover:border-cyan-300/40 hover:text-white",
        heroMetric: "border-white/10 bg-white/5 shadow-none",
        metricValue: "text-white",
        metricLabel: "text-slate-300",
        liveShell:
          "border-white/10 bg-[#07192f]/95 shadow-[0_30px_90px_rgba(0,0,0,0.35)]",
        liveBadge: "bg-emerald-400/12 text-emerald-300",
        liveTitle: "text-white",
        livePanel: "bg-[#06253c] text-white shadow-lg shadow-black/20",
        liveTag: "border-white/10 bg-white/5 text-cyan-100",
        cardShell: "border-white/10 bg-[#091b32] text-white shadow-sm",
        cardLabel: "text-cyan-100/75",
        cardText: "text-slate-300",
        sectionSurface:
          "border-white/10 bg-[#07192f]/95 text-white shadow-[0_20px_50px_rgba(0,0,0,0.24)]",
        sectionTitle: "text-white",
        sectionCopy: "text-slate-300",
        stepCard: "border-white/10 bg-white/5 text-white shadow-sm",
        stepBadge: "bg-cyan-400/15 text-cyan-100",
        whySurface:
          "border-white/10 bg-[#091b32]/95 text-white shadow-[0_20px_50px_rgba(0,0,0,0.22)]",
        whyCard: "border-white/10 bg-white/5 text-slate-200",
        whyTag: "border-cyan-300/20 bg-cyan-300/10 text-cyan-100",
        ctaSurface:
          "border-white/10 bg-[#06142B] text-white shadow-[0_24px_70px_rgba(0,0,0,0.28)]",
        ctaSecondary:
          "border-white/10 bg-white/10 text-white hover:bg-white/15",
        ctaPrimary: "bg-white text-[#06142B] hover:-translate-y-0.5",
      }
    : {
        root: "bg-[#eaf7f8] text-[#08233d] selection:bg-accentCyan selection:text-background",
        backdrop:
          "bg-[radial-gradient(circle_at_top_left,_rgba(45,212,191,0.25),_transparent_28%),radial-gradient(circle_at_85%_15%,_rgba(59,130,246,0.15),_transparent_24%),linear-gradient(180deg,_#f4fbfc_0%,_#e6f4f5_55%,_#ddf0f2_100%)]",
        ambientLeft: "bg-cyan-300/30",
        ambientRight: "bg-emerald-200/40",
        grid: "opacity-[0.18] [background-image:linear-gradient(rgba(8,35,61,0.12)_1px,transparent_1px),linear-gradient(90deg,rgba(8,35,61,0.12)_1px,transparent_1px)]",
        header:
          "border border-white/70 bg-white/75 text-slate-900 shadow-[0_18px_60px_rgba(15,118,110,0.08)]",
        brandKicker: "text-cyan-700",
        brandTitle: "text-slate-900",
        navLink: "text-slate-600 hover:bg-cyan-50 hover:text-cyan-800",
        secondaryButton:
          "border-slate-200 bg-white text-slate-700 hover:border-cyan-300 hover:text-cyan-800",
        primaryButton:
          "bg-[#0c7182] text-white shadow-lg shadow-cyan-500/20 hover:-translate-y-0.5 hover:bg-[#095c6a]",
        toggleButton:
          "border-cyan-200 bg-white/85 text-cyan-800 hover:border-cyan-300 hover:bg-white",
        notice: "border-amber-200 bg-amber-50/90 text-amber-800",
        pill: "border-cyan-200 bg-white/80 text-cyan-800 shadow-sm",
        heroKicker:
          "border border-cyan-200 bg-white/80 text-cyan-800 shadow-sm",
        heroTitle: "text-slate-950",
        heroText: "text-slate-600",
        heroPrimary:
          "bg-[#0c7182] text-white shadow-[0_20px_45px_rgba(12,113,130,0.26)] hover:-translate-y-0.5 hover:bg-[#095c6a]",
        heroSecondary:
          "border border-slate-200 bg-white text-slate-700 hover:border-cyan-300 hover:text-cyan-800",
        heroMetric:
          "border border-white/80 bg-white/90 shadow-[0_12px_35px_rgba(15,118,110,0.08)]",
        metricValue: "text-slate-950",
        metricLabel: "text-slate-600",
        liveShell:
          "border border-white/75 bg-white/85 shadow-[0_30px_90px_rgba(15,118,110,0.14)] backdrop-blur-xl",
        liveBadge: "bg-emerald-50 text-emerald-700",
        liveTitle: "text-slate-900",
        livePanel: "bg-[#06253c] text-white shadow-lg shadow-slate-300/20",
        liveTag: "border border-white/10 bg-white/5 text-cyan-100",
        cardShell: "border border-slate-200 bg-white text-slate-900 shadow-sm",
        cardLabel: "text-cyan-700",
        cardText: "text-slate-600",
        sectionSurface:
          "border border-cyan-100 bg-white/85 text-slate-900 shadow-[0_20px_50px_rgba(15,118,110,0.08)]",
        sectionTitle: "text-slate-900",
        sectionCopy: "text-slate-600",
        stepCard: "border border-slate-200 bg-slate-50 text-slate-900",
        stepBadge: "bg-[#06253c] text-white",
        whySurface:
          "border border-white/75 bg-white/90 text-slate-900 shadow-[0_20px_50px_rgba(15,118,110,0.08)]",
        whyCard: "border border-slate-200 bg-slate-50 text-slate-700",
        whyTag: "border border-cyan-100 bg-cyan-50 text-cyan-800",
        ctaSurface:
          "border border-white/75 bg-[#06253c] text-white shadow-[0_24px_70px_rgba(6,37,60,0.24)]",
        ctaSecondary:
          "border border-white/15 bg-white/10 text-white hover:bg-white/15",
        ctaPrimary: "bg-white text-[#06253c] hover:-translate-y-0.5",
      };

  return (
    <div className={`relative min-h-screen overflow-hidden ${theme.root}`}>
      <div className={`absolute inset-0 ${theme.backdrop}`} />
      <div
        className={`absolute left-[-6rem] top-20 h-72 w-72 rounded-full ${theme.ambientLeft} blur-3xl`}
      />
      <div
        className={`absolute bottom-0 right-[-4rem] h-96 w-96 rounded-full ${theme.ambientRight} blur-3xl`}
      />
      <div
        className={`absolute inset-0 ${theme.grid} [background-size:42px_42px]`}
      />

      <header className="relative z-10 mx-auto max-w-7xl px-4 pt-5 sm:px-6 lg:px-8">
        <div
          className={`flex flex-col gap-4 rounded-[1.75rem] px-5 py-4 backdrop-blur-xl md:flex-row md:items-center md:justify-between ${theme.header}`}
        >
          <div className="flex items-center gap-3">
            <div
              className={`flex h-12 w-12 items-center justify-center rounded-2xl ${isDarkMode ? "bg-cyan-400/10 text-cyan-300" : "bg-[#0c7182] text-white"} shadow-lg shadow-cyan-400/20`}
            >
              <Waves size={24} />
            </div>
            <div>
              <p
                className={`text-xs font-semibold uppercase tracking-[0.35em] ${theme.brandKicker}`}
              >
                AquaLink
              </p>
              <h1
                className={`text-lg font-semibold tracking-tight ${theme.brandTitle}`}
              >
                Nexus Platform
              </h1>
            </div>
          </div>

          <nav className="flex flex-wrap items-center gap-3 text-sm font-medium">
            <a
              href="#capabilities"
              className={`rounded-full px-3 py-2 transition-colors ${theme.navLink}`}
            >
              Capabilities
            </a>
            <a
              href="#workflow"
              className={`rounded-full px-3 py-2 transition-colors ${theme.navLink}`}
            >
              Workflow
            </a>
            <a
              href="#security"
              className={`rounded-full px-3 py-2 transition-colors ${theme.navLink}`}
            >
              Assurance
            </a>
          </nav>

          <div className="flex flex-wrap items-center gap-3">
            <button
              type="button"
              onClick={() => setIsDarkMode((current) => !current)}
              className={`inline-flex items-center gap-2 rounded-full border px-4 py-2 text-sm font-semibold transition-all ${theme.toggleButton}`}
              aria-label={
                isDarkMode ? "Switch to light mode" : "Switch to dark mode"
              }
            >
              {isDarkMode ? <Sun size={16} /> : <Moon size={16} />}
              <span>{isDarkMode ? "Light mode" : "Dark mode"}</span>
            </button>
            <button
              type="button"
              onClick={onOpenSignIn}
              className={`rounded-full px-4 py-2 text-sm font-semibold transition-all ${theme.secondaryButton}`}
            >
              Sign in
            </button>
            <button
              type="button"
              onClick={onOpenSignUp}
              className={`inline-flex items-center gap-2 rounded-full px-4 py-2 text-sm font-semibold transition-all ${theme.primaryButton}`}
            >
              Access platform <ArrowRight size={16} />
            </button>
          </div>
        </div>
      </header>

      <main className="relative z-10 mx-auto max-w-7xl px-4 pb-20 pt-10 sm:px-6 lg:px-8 lg:pb-24 lg:pt-14">
        {!isSupabaseConfigured && (
          <div
            className={`mb-6 rounded-2xl px-4 py-3 text-sm shadow-sm ${theme.notice}`}
          >
            Access configuration is not connected yet. Add the project URL and
            public key in the frontend{" "}
            <span className="font-semibold">.env</span> file to enable sign-in.
          </div>
        )}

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
              className={`absolute inset-0 rounded-[2rem] blur-3xl ${isDarkMode ? "bg-cyan-400/15" : "bg-cyan-200/30"}`}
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
                      className={`mb-4 inline-flex rounded-2xl p-3 ${isDarkMode ? "bg-cyan-400/10 text-cyan-200" : "bg-cyan-50 text-cyan-700"}`}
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

        <section id="capabilities" className="mt-16 grid gap-6 lg:grid-cols-3">
          {pillars.map((pillar) => (
            <article
              key={pillar.title}
              className={`flex h-full min-h-[220px] flex-col rounded-[1.75rem] p-6 ${theme.sectionSurface}`}
            >
              <div
                className={`mb-5 inline-flex rounded-2xl p-3 ${isDarkMode ? "bg-cyan-400/10 text-cyan-200" : "bg-cyan-50 text-cyan-700"}`}
              >
                <pillar.icon size={22} />
              </div>
              <h3 className={`text-xl font-semibold ${theme.sectionTitle}`}>
                {pillar.title}
              </h3>
              <p className={`mt-3 text-sm leading-7 ${theme.sectionCopy}`}>
                {pillar.copy}
              </p>
            </article>
          ))}
        </section>

        <section
          id="workflow"
          className={`mt-16 rounded-[2rem] p-6 sm:p-8 ${theme.sectionSurface}`}
        >
          <div className="max-w-2xl">
            <p
              className={`text-sm font-semibold uppercase tracking-[0.35em] ${theme.cardLabel}`}
            >
              How AquaLink works
            </p>
            <h3
              className={`mt-3 text-3xl font-semibold tracking-tight ${theme.sectionTitle}`}
            >
              A clear workflow from raw data to action
            </h3>
          </div>

          <div className="mt-8 grid gap-4 lg:grid-cols-3">
            {workflowSteps.map((step, index) => (
              <div
                key={step.title}
                className={`flex h-full min-h-[180px] flex-col rounded-3xl p-5 ${theme.stepCard}`}
              >
                <div
                  className={`mb-4 flex h-10 w-10 items-center justify-center rounded-2xl text-sm font-semibold ${theme.stepBadge}`}
                >
                  0{index + 1}
                </div>
                <h4 className="text-lg font-semibold text-inherit">
                  {step.title}
                </h4>
                <p className={`mt-2 text-sm leading-6 ${theme.sectionCopy}`}>
                  {step.text}
                </p>
              </div>
            ))}
          </div>
        </section>

        <section
          id="security"
          className={`mt-16 rounded-[2rem] p-7 ${theme.whySurface}`}
        >
          <div className="flex items-start justify-between gap-6">
            <div>
              <p
                className={`text-sm font-semibold uppercase tracking-[0.35em] ${theme.cardLabel}`}
              >
                Why it matters
              </p>
              <h3
                className={`mt-3 text-3xl font-semibold tracking-tight ${theme.sectionTitle}`}
              >
                Faster decisions for a healthier coast
              </h3>
            </div>
            <div
              className={`rounded-2xl p-3 ${isDarkMode ? "bg-cyan-400/10 text-cyan-200" : "bg-cyan-50 text-cyan-700"}`}
            >
              <Leaf size={22} />
            </div>
          </div>

          <div className="mt-6 grid gap-4 sm:grid-cols-2">
            {[
              "Reduce manual cross-referencing between silos.",
              "Detect invasive species and ecosystem change earlier.",
              "Support sustainable fisheries with unified evidence.",
              "Produce traceable outputs for policy and research.",
            ].map((item) => (
              <div
                key={item}
                className={`flex min-h-[112px] items-center rounded-3xl px-4 py-4 text-sm leading-6 ${theme.whyCard}`}
              >
                {item}
              </div>
            ))}
          </div>

          <div className="mt-6 flex flex-wrap gap-3">
            {[
              "Oceanography",
              "Fisheries",
              "Biodiversity",
              "eDNA",
              "FAIR metadata",
            ].map((item) => (
              <span
                key={item}
                className={`rounded-full px-3 py-2 text-xs font-semibold uppercase tracking-[0.25em] ${theme.whyTag}`}
              >
                {item}
              </span>
            ))}
          </div>
        </section>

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
      </main>
    </div>
  );
}
