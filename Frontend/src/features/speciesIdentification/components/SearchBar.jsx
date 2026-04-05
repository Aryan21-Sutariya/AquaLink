import React from 'react';
import { Search } from 'lucide-react';

export default function SearchBar() {
  return (
    <div className="flex flex-col md:flex-row items-center gap-4 bg-[#0A1224]/50 border border-white/5 rounded-2xl p-4 shadow-lg">
      <div className="relative flex-1 w-full">
        <div className="absolute inset-y-0 left-4 flex items-center pointer-events-none">
          <Search size={18} className="text-textSecondary" />
        </div>
        <input
          type="text"
          placeholder="Search by species name, family, or upload an image..."
          className="w-full bg-[#0F1A30] border border-white/10 rounded-xl py-3 pl-12 pr-4 text-sm text-textPrimary placeholder:text-textSecondary/70 focus:outline-none focus:border-accentCyan/50 focus:ring-1 focus:ring-accentCyan/50 transition-all"
        />
      </div>
      
      <button className="w-full md:w-auto px-6 py-3 bg-panel border-2 border-accentTeal/30 text-accentTeal rounded-xl text-sm font-medium hover:bg-accentTeal/10 hover:border-accentTeal/60 transition-all whitespace-nowrap shadow-[0_0_15px_rgba(0,209,178,0.1)]">
        Upload Image
      </button>
    </div>
  );
}
