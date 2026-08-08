import React, { useEffect, useState } from "react";
import {
  BrainCircuit,
  Database,
  Fish,
  Globe2,
  Layers3,
  Zap,
} from "lucide-react";
import LandingHeader from "./components/LandingHeader";
import HeroSection from "./components/HeroSection";
import CapabilitiesSection from "./components/CapabilitiesSection";
import WorkflowSection from "./components/WorkflowSection";
import ValuePropsSection from "./components/ValuePropsSection";
import CTASection from "./components/CTASection";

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

      <LandingHeader
        theme={theme}
        isDarkMode={isDarkMode}
        setIsDarkMode={setIsDarkMode}
        onOpenSignIn={onOpenSignIn}
        onOpenSignUp={onOpenSignUp}
      />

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

        <HeroSection
          theme={theme}
          isDarkMode={isDarkMode}
          onOpenSignIn={onOpenSignIn}
          onOpenSignUp={onOpenSignUp}
          intelligenceCards={intelligenceCards}
        />

        <CapabilitiesSection
          theme={theme}
          isDarkMode={isDarkMode}
          pillars={pillars}
        />

        <WorkflowSection theme={theme} workflowSteps={workflowSteps} />

        <ValuePropsSection theme={theme} isDarkMode={isDarkMode} />

        <CTASection
          theme={theme}
          onOpenSignIn={onOpenSignIn}
          onOpenSignUp={onOpenSignUp}
        />
      </main>
    </div>
  );
}
