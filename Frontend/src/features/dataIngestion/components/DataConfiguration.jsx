import React from 'react';
import { ChevronDown, Calendar } from 'lucide-react';

export default function DataConfiguration() {
  return (
    <div className="glass-panel p-6 rounded-2xl">
      <h3 className="text-accentCyan font-medium mb-6">Data Configuration</h3>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="md:col-span-2">
          <label className="block text-sm text-textSecondary mb-2 font-medium">Data Type</label>
          <div className="relative">
            <select className="w-full bg-[#06142B]/50 border border-white/10 rounded-lg px-4 py-3 text-textPrimary appearance-none focus:outline-none focus:border-accentCyan/50 transition-colors">
              <option>Oceanographic</option>
              <option>Species Identification</option>
              <option>Spatial Mapping Output</option>
            </select>
            <ChevronDown className="absolute right-4 top-1/2 -translate-y-1/2 text-textSecondary pointer-events-none" size={18} />
          </div>
        </div>
        
        <div>
          <label className="block text-sm text-textSecondary mb-2 font-medium">Survey Date</label>
          <div className="relative">
            <input 
              type="text" 
              placeholder="mm/dd/yyyy"
              className="w-full bg-[#06142B]/50 border border-white/10 rounded-lg px-4 py-3 text-textPrimary focus:outline-none focus:border-accentCyan/50 transition-colors"
            />
            <Calendar className="absolute right-4 top-1/2 -translate-y-1/2 text-textSecondary pointer-events-none" size={18} />
          </div>
        </div>

        <div>
          <label className="block text-sm text-textSecondary mb-2 font-medium">Survey Location</label>
          <input 
            type="text" 
            placeholder="e.g., Pacific Ocean, 34.5°N"
            className="w-full bg-[#06142B]/50 border border-white/10 rounded-lg px-4 py-3 text-textPrimary focus:outline-none focus:border-accentCyan/50 transition-colors"
          />
        </div>
      </div>
    </div>
  );
}
