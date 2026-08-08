import React from 'react';

const PARAMETERS = [
  { id: 'temperature', label: 'Temperature' },
  { id: 'salinity', label: 'Salinity' },
  { id: 'ph', label: 'pH Level' },
  { id: 'dissolved_oxygen', label: 'Dissolved Oxygen' },
  { id: 'chlorophyll', label: 'Chlorophyll' },
  { id: 'wave_height', label: 'Wave Height' }
];

const TIME_RANGES = [
  { id: '1', label: 'Last 24 Hours' },
  { id: '3', label: 'Last 3 Days' },
  { id: '7', label: 'Last 7 Days' },
  { id: '10', label: 'Last 10 Days' },
];

export default function FilterControls({ timeRange, setTimeRange, parameterX, setParameterX, parameterY, setParameterY, hasObservations }) {
  
  return (
    <div className="bg-panel border border-white/5 rounded-2xl p-4 shadow-lg flex flex-col lg:flex-row gap-6 relative z-[500]">
      
      {/* Time Range */}
      <div className="flex-1 flex flex-col relative group">
        <label className="text-xs text-textSecondary uppercase tracking-wider mb-2 font-medium">Time Range</label>
        <div className="relative">
            <select 
              value={timeRange}
              onChange={(e) => setTimeRange(e.target.value)}
              disabled={!hasObservations}
              className="w-full appearance-none bg-[#030914]/50 border border-white/10 text-white px-3 py-2 rounded-lg focus:outline-none focus:border-accentCyan/50 focus:ring-1 focus:ring-accentCyan/50 transition-all font-medium text-sm cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {TIME_RANGES.map(t => (
                <option key={t.id} value={t.id} className="bg-[#0A1628] text-white py-1">
                  {t.label}
                </option>
              ))}
            </select>
            <div className="pointer-events-none absolute inset-y-0 right-0 flex items-center px-3 text-white/50">
               <svg className="fill-current h-4 w-4" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20"><path d="M5.293 7.293a1 1 0 011.414 0L10 10.586l3.293-3.293a1 1 0 111.414 1.414l-4 4a1 1 0 01-1.414 0l-4-4a1 1 0 010-1.414z"/></svg>
            </div>
        </div>
      </div>

      <div className="hidden lg:block w-px bg-white/10 my-1 relative z-[400]"></div>

      {/* X Parameter */}
      <div className="flex-1 flex flex-col relative group">
        <label className="text-xs text-textSecondary uppercase tracking-wider mb-2 font-medium">X Axis (Primary)</label>
         <div className="relative">
            <select 
              value={parameterX}
              onChange={(e) => setParameterX(e.target.value)}
              disabled={!hasObservations}
              className="w-full appearance-none bg-[#030914]/50 border border-white/10 text-[#00E5FF] px-3 py-2 rounded-lg focus:outline-none focus:border-accentCyan/50 focus:ring-1 focus:ring-accentCyan/50 transition-all font-medium text-sm cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {PARAMETERS.map(t => (
                <option key={t.id} value={t.id} className="bg-[#0A1628] text-[#00E5FF] py-1">
                  {t.label}
                </option>
              ))}
            </select>
            <div className="pointer-events-none absolute inset-y-0 right-0 flex items-center px-3 text-[#00E5FF]/70">
               <svg className="fill-current h-4 w-4" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20"><path d="M5.293 7.293a1 1 0 011.414 0L10 10.586l3.293-3.293a1 1 0 111.414 1.414l-4 4a1 1 0 01-1.414 0l-4-4a1 1 0 010-1.414z"/></svg>
            </div>
        </div>
      </div>

      {/* Y Parameter */}
      <div className="flex-1 flex flex-col relative group">
        <label className="text-xs text-textSecondary uppercase tracking-wider mb-2 font-medium">Y Axis (Secondary)</label>
         <div className="relative">
            <select 
              value={parameterY}
              onChange={(e) => setParameterY(e.target.value)}
              disabled={!hasObservations}
              className="w-full appearance-none bg-[#030914]/50 border border-white/10 text-[#c084fc] px-3 py-2 rounded-lg focus:outline-none focus:border-purple-500/50 focus:ring-1 focus:ring-purple-500/50 transition-all font-medium text-sm cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {PARAMETERS.map(t => (
                <option key={t.id} value={t.id} className="bg-[#0A1628] text-[#c084fc] py-1" disabled={t.id === parameterX}>
                  {t.label} 
                </option>
              ))}
            </select>
            <div className="pointer-events-none absolute inset-y-0 right-0 flex items-center px-3 text-[#c084fc]/70">
               <svg className="fill-current h-4 w-4" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20"><path d="M5.293 7.293a1 1 0 011.414 0L10 10.586l3.293-3.293a1 1 0 111.414 1.414l-4 4a1 1 0 01-1.414 0l-4-4a1 1 0 010-1.414z"/></svg>
            </div>
        </div>
      </div>

      <div className="hidden lg:block w-px bg-white/10 my-1 relative z-[400]"></div>

      {/* Preset Quick Links */}
      <div className="flex-[0.8] flex flex-col">
        <label className="text-xs text-textSecondary uppercase tracking-wider mb-2 font-medium">Quick Pairs</label>
        <div className="flex gap-2">
           <button 
             onClick={() => { setParameterX('chlorophyll'); setParameterY('dissolved_oxygen'); }}
             disabled={!hasObservations}
             className="flex-1 bg-white/5 hover:bg-white/10 text-xs px-2 py-2 rounded-lg border border-white/5 transition-all text-white disabled:opacity-50 disabled:cursor-not-allowed"
            >
             Chl - DO
           </button>
           <button 
             onClick={() => { setParameterX('temperature'); setParameterY('salinity'); }}
             disabled={!hasObservations}
             className="flex-1 bg-white/5 hover:bg-white/10 text-xs px-2 py-2 rounded-lg border border-white/5 transition-all text-white disabled:opacity-50 disabled:cursor-not-allowed"
            >
             Temp - Sal
           </button>
        </div>
      </div>

    </div>
  );
}
