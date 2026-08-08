import React from 'react';

const ENV_PARAMS = [
  { id: 'temperature', label: 'Temperature' },
  { id: 'salinity', label: 'Salinity' },
  { id: 'ph', label: 'pH Level' },
  { id: 'dissolved_oxygen', label: 'Dissolved Oxygen' },
  { id: 'chlorophyll', label: 'Chlorophyll' },
  { id: 'wave_height', label: 'Wave Height' }
];

const SPATIAL_LAYERS = [
  { id: 'species', label: 'Species Distribution' },
  { id: 'habitat', label: 'Habitat Zones' },
  { id: 'bathy', label: 'Bathymetry' },
  { id: 'mpa', label: 'Marine Protected Areas' }
];

export default function FiltersPanel({ activeParam, setActiveParam, targetRegionConfig, latestData }) {
  
  // Format Date Safely
  let latestUpdateStr = 'N/A';
  if (latestData && latestData.timestamp) {
     try {
       const d = new Date(latestData.timestamp);
       latestUpdateStr = d.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric', hour: '2-digit', minute: '2-digit', timeZoneName: 'short' });
     } catch(e) {
       latestUpdateStr = 'Invalid Date';
     }
  }

  const locationCount = targetRegionConfig?.station_count ?? 0;
  const dataPoints = targetRegionConfig?.observation_count ?? 0;
  const isDataAvailable = locationCount > 0;

  return (
    <div className="flex flex-col gap-6 w-full h-[600px] overflow-y-auto no-scrollbar pb-4 pr-2">
      
      {/* Parameter Filters */}
      <div className="bg-panel border border-white/5 rounded-2xl p-5 shadow-lg">
        <h3 className="text-sm font-medium text-accentCyan mb-4 tracking-wide">Parameter Layers</h3>
        
        <div className="space-y-3">
          {ENV_PARAMS.map((param) => (
            <label key={param.id} className="flex items-center gap-3 cursor-pointer group whitespace-nowrap">
              <div className="relative flex items-center justify-center w-4 h-4">
                <input 
                  type="radio" 
                  name="envParams"
                  value={param.id}
                  checked={activeParam === param.id}
                  onChange={() => setActiveParam(param.id)}
                  disabled={!isDataAvailable}
                  className="peer appearance-none w-full h-full border border-white/20 rounded-full bg-[#060D1A] checked:border-accentCyan cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed"
                />
                <div className="absolute w-2 h-2 rounded-full bg-accentCyan opacity-0 peer-checked:opacity-100 pointer-events-none transition-opacity" />
              </div>
              <span className={`text-sm transition-colors ${!isDataAvailable ? 'text-textSecondary/50' : 'text-textPrimary group-hover:text-white'}`}>
                  {param.label}
              </span>
            </label>
          ))}
        </div>
      </div>

      {/* Spatial Layers */}
      <div className="bg-panel border border-white/5 rounded-2xl p-5 shadow-lg opacity-80">
        <h3 className="text-sm font-medium text-[#c084fc] mb-3 tracking-wide">Spatial Layers <span className="text-[10px] bg-[#c084fc]/10 text-[#c084fc] px-2 py-0.5 rounded-full ml-1 font-medium">SOON</span></h3>
        
        <div className="space-y-3">
          {SPATIAL_LAYERS.map((layer) => (
            <label key={layer.id} className="flex items-center gap-3 cursor-not-allowed opacity-50">
              <div className="relative flex items-center justify-center w-[18px] h-[18px]">
                <input 
                  type="checkbox" 
                  disabled
                  className="appearance-none w-full h-full border border-white/20 rounded-sm bg-[#060D1A]"
                />
              </div>
              <span className="text-sm text-textSecondary">{layer.label}</span>
            </label>
          ))}
        </div>
      </div>

      {/* Monitoring Information dynamically extracted using Region configs natively */}
      <div className="bg-panel border border-white/5 rounded-2xl p-5 shadow-lg mt-auto">
        <h3 className="text-sm font-medium text-accentTeal mb-4 tracking-wide">Monitoring Information</h3>
        
        <div className="space-y-3 flex flex-col">
          <div className="bg-[#030914] p-3 rounded-lg border border-white/5">
             <div className="text-xs text-textSecondary mb-1 font-medium">Selected Region</div>
             <div className="text-white text-sm">{targetRegionConfig?.region_name || 'N/A'}</div>
          </div>
          
          <div className="bg-[#030914] p-3 rounded-lg border border-white/5">
             <div className="text-xs text-textSecondary mb-1 font-medium">Monitoring Locations</div>
             <div className="text-accentCyan text-sm font-medium">{locationCount} location(s)</div>
          </div>
          
          <div className="bg-[#030914] p-3 rounded-lg border border-white/5">
             <div className="text-xs text-textSecondary mb-1 font-medium">Latest Observation</div>
             <div className="text-white/90 text-xs">{latestUpdateStr}</div>
          </div>

          <div className="bg-[#030914] p-3 rounded-lg border border-white/5">
             <div className="text-xs text-textSecondary mb-1 font-medium">Data Points</div>
             <div className="text-emerald-400 text-sm font-medium">{dataPoints}</div>
          </div>

          <div className="bg-[#030914] p-3 rounded-lg border border-white/5">
             <div className="text-xs text-textSecondary mb-1 font-medium">Update Frequency</div>
             <div className="text-textSecondary text-xs">Hourly API Aggregate</div>
          </div>
        </div>
      </div>

    </div>
  );
}
