import React from 'react';
import { Check } from 'lucide-react';

const parameters = [
  { id: 'temp', label: 'Temperature', defaultChecked: true, color: 'bg-blue-500' },
  { id: 'salinity', label: 'Salinity', defaultChecked: true, color: 'bg-blue-500' },
  { id: 'ph', label: 'pH Level', defaultChecked: false, color: 'bg-blue-500' },
  { id: 'do', label: 'Dissolved Oxygen', defaultChecked: false, color: 'bg-blue-500' },
  { id: 'bio', label: 'Biodiversity', defaultChecked: false, color: 'bg-blue-500' }
];

export default function FiltersPanel() {
  return (
    <div className="flex flex-col gap-6">
      
      {/* Parameter Filters */}
      <div className="bg-[#0A1224] border border-white/5 rounded-2xl p-5">
        <h3 className="text-sm font-medium text-accentCyan mb-4">Parameter Filters</h3>
        
        <div className="space-y-3">
          {parameters.map((param) => (
            <label key={param.id} className="flex items-center gap-3 cursor-pointer group">
              <div className="relative flex items-center justify-center w-[18px] h-[18px]">
                <input 
                  type="checkbox" 
                  defaultChecked={param.defaultChecked}
                  className="peer appearance-none w-full h-full border border-white/20 rounded-sm bg-[#060D1A] checked:bg-blue-500 checked:border-blue-500 transition-colors cursor-pointer"
                />
                <Check size={12} className="absolute text-white opacity-0 peer-checked:opacity-100 pointer-events-none" strokeWidth={3} />
              </div>
              <span className="text-sm text-textPrimary group-hover:text-white transition-colors">{param.label}</span>
            </label>
          ))}
        </div>
      </div>

      {/* Station Info */}
      <div className="bg-[#0A1224] border border-white/5 rounded-2xl p-5">
        <h3 className="text-sm font-medium text-accentTeal mb-4">Station Info</h3>
        
        <div className="space-y-3">
          <div className="bg-[#060D1A] p-3 rounded-lg border border-white/5">
            <div className="text-xs text-textSecondary mb-1">Total Stations</div>
            <div className="text-accentCyan font-medium">156</div>
          </div>
          
          <div className="bg-[#060D1A] p-3 rounded-lg border border-white/5">
            <div className="text-xs text-textSecondary mb-1">Online</div>
            <div className="text-emerald-400 font-medium">153</div>
          </div>
          
          <div className="bg-[#060D1A] p-3 rounded-lg border border-white/5">
            <div className="text-xs text-textSecondary mb-1">Offline</div>
            <div className="text-rose-400 font-medium">3</div>
          </div>
        </div>
      </div>

    </div>
  );
}
