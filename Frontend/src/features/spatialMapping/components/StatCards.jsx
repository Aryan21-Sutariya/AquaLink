import React from 'react';

const stats = [
  {
    label: 'Coverage Area',
    value: '24,500 km²',
    subValue: 'Mapped regions',
    valueColor: 'text-accentCyan',
    subColor: 'text-textSecondary'
  },
  {
    label: 'Active Stations',
    value: '156',
    subValue: 'Real-time tracking',
    valueColor: 'text-emerald-400',
    subColor: 'text-emerald-400/70'
  },
  {
    label: 'Species Mapped',
    value: '342',
    subValue: 'Distribution data',
    valueColor: 'text-textPrimary',
    subColor: 'text-textSecondary'
  }
];

export default function StatCards() {
  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
      {stats.map((stat, idx) => (
        <div 
          key={idx}
          className="bg-[#0A1224] border border-white/5 rounded-2xl p-5 shadow-lg group hover:border-white/10 transition-colors"
        >
          <div className="text-xs text-textSecondary mb-2 font-medium">
            {stat.label}
          </div>
          <div className={`text-[28px] font-semibold tracking-tight leading-none mb-2 ${stat.valueColor}`}>
            {stat.value}
          </div>
          <div className={`text-xs ${stat.subColor}`}>
            {stat.subValue}
          </div>
        </div>
      ))}
    </div>
  );
}
