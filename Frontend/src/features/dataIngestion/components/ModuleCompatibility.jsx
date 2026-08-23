import React from 'react';
import { CheckCircle2, XCircle } from 'lucide-react';

export default function ModuleCompatibility({ result }) {
  if (!result || !result.compatibility_result) return null;

  const comp = result.compatibility_result;
  
  const moduleMap = {
    'oceanographic': 'Oceanographic',
    'species_identification': 'Species Identification',
    'spatial_mapping': 'Spatial Mapping'
  };

  const displayModules = Object.keys(moduleMap);

  return (
    <div className="glass-panel p-6 rounded-2xl animate-in fade-in slide-in-from-bottom-4 duration-500">
      <h3 className="text-accentCyan font-medium mb-4">AquaLink Module Compatibility</h3>
      <p className="text-sm text-textSecondary mb-6">{comp.recommendation}</p>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {displayModules.map(rawMod => {
          const isAvailable = comp.available_modules?.includes(rawMod);
          const presentationName = moduleMap[rawMod];
          const active = isAvailable;

          return (
            <div key={rawMod} className={`p-4 rounded-xl border flex flex-col items-center justify-center text-center transition-colors ${active ? 'border-emerald-500/30 bg-emerald-500/10' : 'border-white/5 bg-[#06142B]/30 opacity-70'}`}>
              {active ? (
                <CheckCircle2 size={24} className="text-emerald-400 mb-2" />
              ) : (
                <XCircle size={24} className="text-red-400/50 mb-2" />
              )}
              <span className={`text-sm font-medium ${active ? 'text-emerald-200' : 'text-textSecondary'}`}>
                {presentationName}
              </span>
              <span className="text-[10px] mt-1 text-textSecondary uppercase tracking-wider">
                {active ? 'Available' : 'Unavailable'}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
