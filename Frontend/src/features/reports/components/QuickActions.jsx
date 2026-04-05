import React from 'react';
import { FileText, BarChart2, TrendingUp, Database } from 'lucide-react';

const actions = [
  {
    title: 'Full Report',
    subtitle: 'Comprehensive analysis',
    icon: FileText,
    theme: 'cyan'
  },
  {
    title: 'Species Report',
    subtitle: 'Biodiversity summary',
    icon: BarChart2,
    theme: 'emerald'
  },
  {
    title: 'Ocean Trends',
    subtitle: 'Environmental changes',
    icon: TrendingUp,
    theme: 'blue'
  },
  {
    title: 'Data Export',
    subtitle: 'Raw dataset',
    icon: Database,
    theme: 'purple'
  }
];

const themeColors = {
  cyan: 'border-cyan-500/30 bg-cyan-500/10 text-cyan-400 hover:bg-cyan-500/20 hover:border-cyan-500/50 shadow-[0_0_15px_rgba(6,182,212,0.15)]',
  emerald: 'border-emerald-500/30 bg-emerald-500/10 text-emerald-400 hover:bg-emerald-500/20 hover:border-emerald-500/50 shadow-[0_0_15px_rgba(16,185,129,0.15)]',
  blue: 'border-blue-500/30 bg-blue-500/10 text-blue-400 hover:bg-blue-500/20 hover:border-blue-500/50 shadow-[0_0_15px_rgba(59,130,246,0.15)]',
  purple: 'border-purple-500/30 bg-purple-500/10 text-purple-400 hover:bg-purple-500/20 hover:border-purple-500/50 shadow-[0_0_15px_rgba(168,85,247,0.15)]'
};

export default function QuickActions() {
  return (
    <div className="mb-2">
      <h3 className="text-xs font-semibold text-textSecondary uppercase tracking-wider mb-3">Quick Actions</h3>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {actions.map((action, idx) => {
          const Icon = action.icon;
          return (
            <button key={idx} className={`flex flex-col text-left p-4 rounded-xl border transition-all duration-300 ${themeColors[action.theme]}`}>
              <Icon size={18} className="mb-3 opacity-90" />
              <span className="text-sm font-semibold tracking-wide mb-1">{action.title}</span>
              <span className="text-[11px] opacity-70 tracking-wide text-white">{action.subtitle}</span>
            </button>
          )
        })}
      </div>
    </div>
  );
}
