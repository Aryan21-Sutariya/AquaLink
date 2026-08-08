import React from "react";

export default function WorkflowSection({ theme, workflowSteps }) {
  return (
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
  );
}
