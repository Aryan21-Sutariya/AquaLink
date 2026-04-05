import React from 'react';

const stats = [
  {
    label: 'Variables Analyzed',
    value: '23',
    subLabel: 'Oceanographic & biological',
    valueColor: 'text-[#e9c0e9]' // subtle pink/purple text from screenshot for the first item
  },
  {
    label: 'Data Points',
    value: '1.2M',
    subLabel: 'Cross-referenced records',
    valueColor: 'text-[#60a5fa]' // standard strong blue
  },
  {
    label: 'Significant Correlations',
    value: '7',
    subLabel: 'Strong relationships found',
    valueColor: 'text-emerald-400',
    subLabelColor: 'text-emerald-400/80'
  }
];

export default function AnalysisStats() {
  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
      {stats.map((stat, idx) => (
        <div key={idx} className="bg-[#0A1224] border border-white/5 shadow-lg rounded-2xl p-5 group hover:border-white/10 transition-colors">
          <div className="text-[11px] font-medium text-textSecondary mb-2 tracking-wide">
            {stat.label}
          </div>
          <div className={`text-[32px] font-semibold leading-none mb-2 ${stat.valueColor}`}>
            {stat.value}
          </div>
          <div className={`text-xs ${stat.subLabelColor || 'text-textSecondary/80'}`}>
            {stat.subLabel}
          </div>
        </div>
      ))}
    </div>
  );
}
