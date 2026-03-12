import React from 'react';
import { CheckCircle2, AlertTriangle, Circle } from 'lucide-react';

export default function ValidationPipeline() {
  const steps = [
    { name: 'Format validation', status: 'Passed', icon: CheckCircle2, color: 'text-emerald-400', statusColor: 'text-emerald-400' },
    { name: 'Schema compliance', status: 'Passed', icon: CheckCircle2, color: 'text-emerald-400', statusColor: 'text-emerald-400' },
    { name: 'Data quality check', status: 'Warnings', icon: AlertTriangle, color: 'text-yellow-400', statusColor: 'text-yellow-400' },
    { name: 'Metadata extraction', status: 'Pending', icon: Circle, color: 'text-textSecondary/50', statusColor: 'text-textSecondary' },
  ];

  return (
    <div className="glass-panel p-6 rounded-2xl">
      <h3 className="text-accentCyan font-medium mb-6">Validation Pipeline</h3>
      <div className="flex flex-col gap-3">
        {steps.map((step, idx) => {
          const Icon = step.icon;
          return (
            <div key={idx} className={`flex items-center justify-between p-4 rounded-xl border border-white/5 bg-[#06142B]/50`}>
              <div className="flex items-center gap-3">
                <Icon size={18} className={step.color} />
                <span className="text-textPrimary text-sm">{step.name}</span>
              </div>
              <span className={`text-xs font-medium ${step.statusColor}`}>{step.status}</span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
