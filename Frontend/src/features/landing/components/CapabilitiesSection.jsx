import React from "react";

export default function CapabilitiesSection({ theme, isDarkMode, pillars }) {
  return (
    <section id="capabilities" className="mt-16 grid gap-6 lg:grid-cols-3">
      {pillars.map((pillar) => (
        <article
          key={pillar.title}
          className={`flex h-full min-h-[220px] flex-col rounded-[1.75rem] p-6 ${theme.sectionSurface}`}
        >
          <div
            className={`mb-5 inline-flex rounded-2xl p-3 ${
              isDarkMode
                ? "bg-cyan-400/10 text-cyan-200"
                : "bg-cyan-50 text-cyan-700"
            }`}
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
  );
}
