import React from 'react';
import { Layers, Download } from 'lucide-react';

const layers = [
  { id: 'bathy', label: 'Bathymetry', colorClass: 'bg-blue-500', range: 80, checked: true },
  { id: 'habitat', label: 'Habitat Zones', colorClass: 'bg-emerald-500', range: 40, checked: true },
  { id: 'shipping', label: 'Shipping Routes', colorClass: 'bg-orange-500', range: 20, checked: false },
  { id: 'protected', label: 'Protected Areas', colorClass: 'bg-purple-500', range: 60, checked: true },
  { id: 'species', label: 'Species Distribution', colorClass: 'bg-cyan-500', range: 90, checked: true }
];

export default function Sidebar() {
  return (
    <div className="flex flex-col gap-6 h-full">
      
      {/* Map Layers */}
      <div className="bg-[#0A1224] border border-white/5 rounded-2xl p-5 shadow-lg">
        <div className="flex items-center gap-2 mb-6">
          <Layers className="text-accentCyan" size={18} />
          <h3 className="text-sm font-medium text-textPrimary">Map Layers</h3>
        </div>
        
        <div className="space-y-6">
          {layers.map((layer) => (
            <div key={layer.id} className="group">
              <div className="flex items-center justify-between mb-3">
                <label className="flex items-center gap-3 cursor-pointer">
                  <div className="relative flex items-center justify-center w-[16px] h-[16px]">
                    <input 
                      type="checkbox" 
                      defaultChecked={layer.checked}
                      className="peer appearance-none w-full h-full border border-white/20 rounded-[4px] bg-[#060D1A] checked:bg-accentCyan checked:border-accentCyan transition-colors cursor-pointer"
                    />
                    {/* Custom checkmark SVG since lucide icon sizes might be tricky to align perfectly in small box */}
                    <svg className="absolute w-[10px] h-[10px] text-[#060D1A] opacity-0 peer-checked:opacity-100 pointer-events-none" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round">
                      <polyline points="20 6 9 17 4 12"></polyline>
                    </svg>
                  </div>
                  <span className={`text-sm tracking-wide transition-colors ${layer.checked ? 'text-textPrimary' : 'text-textSecondary'}`}>
                    {layer.label}
                  </span>
                </label>
                
                {/* Right side color indicator */}
                <div className={`w-3.5 h-3.5 rounded-sm ${layer.colorClass} ${!layer.checked && 'opacity-30'}`}></div>
              </div>
              
              {/* Custom Range Slider using tailwind */}
              <div className="relative w-full h-1 bg-white/10 rounded-full mt-1.5 ml-7 w-[calc(100%-28px)]">
                <div 
                  className={`absolute top-0 left-0 h-full rounded-full ${layer.colorClass} ${!layer.checked && 'opacity-30'}`} 
                  style={{ width: `${layer.range}%` }}
                ></div>
                <div 
                  className={`absolute top-1/2 -translate-y-1/2 w-2.5 h-2.5 rounded-full bg-white shadow flex items-center justify-center -translate-x-1/2 ${!layer.checked && 'opacity-30'}`}
                  style={{ left: `${layer.range}%` }}
                >
                  <div className={`w-1 h-1 rounded-full ${layer.colorClass}`}></div>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Export Options */}
      <div className="bg-[#0A1224] border border-white/5 rounded-2xl p-5 shadow-lg">
        <h3 className="text-[13px] font-medium text-textSecondary uppercase tracking-wider mb-4">Export Options</h3>
        
        <div className="space-y-3">
          <button className="w-full flex items-center justify-center gap-2 px-4 py-2.5 bg-accentTeal/10 border border-accentTeal/40 text-accentTeal rounded-lg text-sm font-medium hover:bg-accentTeal/20 hover:border-accentTeal/60 transition-all shadow-[0_0_10px_rgba(0,209,178,0.05)]">
            <Download size={16} />
            Export Map (PNG)
          </button>
          
          <button className="w-full flex items-center justify-center gap-2 px-4 py-2.5 bg-[#060D1A] border border-white/10 text-textSecondary rounded-lg text-sm font-medium hover:text-textPrimary hover:bg-white/5 transition-all">
            <Download size={16} />
            Export Layers (GeoJSON)
          </button>
        </div>
      </div>

    </div>
  );
}
