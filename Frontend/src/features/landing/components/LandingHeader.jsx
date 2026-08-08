import React from "react";
import { ArrowRight, Moon, Sun, Waves } from "lucide-react";

export default function LandingHeader({
  theme,
  isDarkMode,
  setIsDarkMode,
  onOpenSignIn,
  onOpenSignUp,
}) {
  return (
    <header className="relative z-10 mx-auto max-w-7xl px-4 pt-5 sm:px-6 lg:px-8">
      <div
        className={`flex flex-col gap-4 rounded-[1.75rem] px-5 py-4 backdrop-blur-xl md:flex-row md:items-center md:justify-between ${theme.header}`}
      >
        <div className="flex items-center gap-3">
          <div
            className={`flex h-12 w-12 items-center justify-center rounded-2xl ${
              isDarkMode ? "bg-cyan-400/10 text-cyan-300" : "bg-[#0c7182] text-white"
            } shadow-lg shadow-cyan-400/20`}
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
  );
}
