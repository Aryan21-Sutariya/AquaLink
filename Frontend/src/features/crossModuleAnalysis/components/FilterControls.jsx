import React from 'react';
import { ChevronDown } from 'lucide-react';

export default function FilterControls() {
  return (
    <div className="flex flex-col lg:flex-row gap-4 w-full">
      
      {/* Species Select */}
      <div className="flex-1 bg-[#0A1224] border border-white/5 rounded-xl p-4 shadow-lg group hover:border-white/10 transition-colors">
        <label className="text-[11px] font-medium text-textSecondary uppercase tracking-wider mb-2 block">Species</label>
        <div className="relative w-full">
          <select className="w-full bg-[#040D1D] appearance-none border border-white/10 text-sm text-textPrimary py-2.5 pl-4 pr-10 rounded-lg cursor-pointer focus:outline-none focus:border-accentCyan/50 transition-colors">
            <option>All Species</option>
            <option>Clownfish</option>
            <option>Blue Tang</option>
            <option>Giant Manta Ray</option>
          </select>
          <ChevronDown size={14} className="absolute right-3 top-1/2 -translate-y-1/2 text-textSecondary pointer-events-none" />
        </div>
      </div>

      {/* Region Select */}
      <div className="flex-1 bg-[#0A1224] border border-white/5 rounded-xl p-4 shadow-lg group hover:border-white/10 transition-colors">
        <label className="text-[11px] font-medium text-textSecondary uppercase tracking-wider mb-2 block">Region</label>
        <div className="relative w-full">
          <select className="w-full bg-[#040D1D] appearance-none border border-white/10 text-sm text-textPrimary py-2.5 pl-4 pr-10 rounded-lg cursor-pointer focus:outline-none focus:border-accentCyan/50 transition-colors">
            <option>Pacific Ocean</option>
            <option>Indian Ocean</option>
            <option>Atlantic Ocean</option>
          </select>
          <ChevronDown size={14} className="absolute right-3 top-1/2 -translate-y-1/2 text-textSecondary pointer-events-none" />
        </div>
      </div>

      {/* Time Range Slider */}
      <div className="flex-[2] bg-[#0A1224] border border-white/5 rounded-xl p-4 shadow-lg flex flex-col justify-between group hover:border-white/10 transition-colors">
        <label className="text-[11px] font-medium text-textSecondary uppercase tracking-wider mb-4 block">Time Range: 1-12 months</label>
        <div className="w-full px-2">
          <div className="relative h-1.5 w-full bg-[#040D1D] rounded-full mt-2">
            <div className="absolute left-0 top-0 h-full w-[60%] bg-[#3b82f6] rounded-full"></div>
            <div className="absolute left-[60%] top-1/2 -translate-y-1/2 -translate-x-1/2 w-3.5 h-3.5 rounded-full bg-accentCyan shadow-[0_0_10px_rgba(0,229,255,0.5)] border-2 border-[#0A1224]"></div>
          </div>
          <div className="flex justify-between items-center mt-3 text-[10px] text-textSecondary">
             <span>1 month</span>
             <span className="opacity-60">6 months</span>
             <span>12 months</span>
          </div>
        </div>
      </div>

    </div>
  );
}
