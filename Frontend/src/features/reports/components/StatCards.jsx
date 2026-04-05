import React from 'react';

const stats = [
  {
    label: 'Reports Generated',
    value: '247',
    subValue: '+18 this month',
    valueColor: 'text-accentCyan',
    subColor: 'text-emerald-400'
  },
  {
    label: 'Data Exports',
    value: '1,423',
    subValue: 'Last 30 days',
    valueColor: 'text-accentTeal',
    subColor: 'text-textSecondary/60'
  },
  {
    label: 'Scheduled Reports',
    value: '12',
    subValue: 'Active automations',
    valueColor: 'text-[#9CC7E6]',
    subColor: 'text-textSecondary/60'
  },
  {
    label: 'Shared Reports',
    value: '89',
    subValue: 'Team collaboration',
    valueColor: 'text-purple-300',
    subColor: 'text-textSecondary/60'
  }
];

export default function StatCards() {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
      {stats.map((stat, idx) => (
        <div 
          key={idx}
          className="bg-[#0A1224] border border-white/5 rounded-2xl p-5 shadow-lg group hover:border-white/10 transition-colors"
        >
          <div className="text-[11px] font-medium tracking-wide text-textSecondary uppercase mb-2">
            {stat.label}
          </div>
          <div className={`text-[28px] font-semibold tracking-tight leading-none mb-2 ${stat.valueColor}`}>
            {stat.value}
          </div>
          <div className={`text-[10px] uppercase font-medium tracking-wide ${stat.subColor}`}>
            {stat.subValue}
          </div>
        </div>
      ))}
    </div>
  );
}
