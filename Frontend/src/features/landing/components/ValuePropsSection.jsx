import React from "react";
import { Leaf } from "lucide-react";

export default function ValuePropsSection({ theme, isDarkMode }) {
  return (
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
          className={`rounded-2xl p-3 ${
            isDarkMode
              ? "bg-cyan-400/10 text-cyan-200"
              : "bg-cyan-50 text-cyan-700"
          }`}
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
  );
}
