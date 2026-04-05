import React from 'react';

const correlations = [
  { label: 'Temperature × Species Diversity', value: 0.78, color: 'bg-emerald-500' },
  { label: 'Temperature × Abundance', value: 0.85, color: 'bg-emerald-500' },
  { label: 'Salinity × Species Diversity', value: 0.45, color: 'bg-amber-500' },
  { label: 'Salinity × Abundance', value: 0.52, color: 'bg-amber-500' },
  { label: 'pH × Species Diversity', value: 0.38, color: 'bg-amber-500' }, // Wait, design has pH x Species yellow/amber, though 0.38 is technically weak
  { label: 'DO × Abundance', value: 0.71, color: 'bg-emerald-500' },
  { label: 'Chlorophyll × Abundance', value: 0.82, color: 'bg-emerald-500' }
];

export default function CorrelationMatrix() {
  return (
    <div className="bg-[#0A1224] border border-white/5 rounded-2xl p-6 shadow-lg flex flex-col h-full">
      <h3 className="text-[15px] font-medium text-accentCyan mb-8">Environmental Correlation Matrix</h3>
      
      <div className="flex-1 space-y-7">
        {correlations.map((item, idx) => (
          <div key={idx} className="group">
            <div className="flex justify-between items-end mb-2">
              <span className="text-xs font-medium text-textPrimary">{item.label}</span>
              <span className={`text-[11px] font-bold px-1.5 py-0.5 rounded ${item.color.replace('bg-', 'text-').replace('500', '400')} bg-white/5`}>
                {item.value.toFixed(2)}
              </span>
            </div>
            <div className="w-full h-1.5 bg-[#040D1D] rounded-full overflow-hidden border border-white/5">
              <div 
                className={`h-full ${item.color} rounded-full transition-all duration-1000 ease-out`}
                style={{ width: `${item.value * 100}%` }}
              ></div>
            </div>
          </div>
        ))}
      </div>

      <div className="mt-10 pt-5 border-t border-white/5">
        <span className="text-[10px] text-textSecondary uppercase tracking-wider block mb-2">Correlation strength</span>
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-1.5">
            <div className="w-2 h-2 rounded-full bg-emerald-500"></div>
            <span className="text-[10px] font-medium text-textPrimary">Strong (0.7-1)</span>
          </div>
          <div className="flex items-center gap-1.5">
            <div className="w-2 h-2 rounded-full bg-amber-500"></div>
            <span className="text-[10px] font-medium text-textPrimary">Moderate (0.4-0.7)</span>
          </div>
          <div className="flex items-center gap-1.5">
            <div className="w-2 h-2 rounded-full bg-rose-500"></div>
            <span className="text-[10px] font-medium text-textPrimary">Weak (0-0.4)</span>
          </div>
        </div>
      </div>
    </div>
  );
}
