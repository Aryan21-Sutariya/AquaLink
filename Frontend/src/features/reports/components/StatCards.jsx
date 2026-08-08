import React from 'react';

export default function StatCards({ metadata, statistics }) {
  if (!metadata || !statistics) return null;
  
  const obsCount = metadata.observation_count || 0;
  const compPercent = metadata.completeness_percentage || 0;
  
  // Safe extraction for variable formats natively
  const avgTemp = statistics['temperature']?.average;
  const avgWave = statistics['wave_height']?.average;
  const paramsCount = Object.keys(statistics).length;

  const stats = [
    {
      label: 'Observations',
      value: obsCount.toString(),
      subValue: 'Validated Datapoints',
      valueColor: 'text-accentCyan',
      subColor: 'text-textSecondary/60'
    },
    {
      label: 'Avg Temperature',
      value: avgTemp !== undefined ? `${avgTemp} °C` : 'N/A',
      subValue: 'Thermal Baseline',
      valueColor: 'text-rose-400',
      subColor: 'text-textSecondary/60'
    },
    {
      label: 'Avg Wave Height',
      value: avgWave !== undefined ? `${avgWave} m` : 'N/A',
      subValue: 'Swell Baseline',
      valueColor: 'text-[#9CC7E6]',
      subColor: 'text-textSecondary/60'
    },
    {
      label: 'Data Completeness',
      value: `${compPercent}%`,
      subValue: 'Coverage Ratio',
      valueColor: compPercent >= 90 ? 'text-emerald-400' : 'text-amber-400',
      subColor: 'text-textSecondary/60'
    }
  ];

  return (
    <div className="flex flex-col mb-4">
        <div className="flex justify-between items-end mb-4 px-1">
            <h3 className="text-sm font-semibold text-textSecondary uppercase tracking-widest">Report Overview KPI</h3>
            <div className="flex gap-4 text-[11px] text-textSecondary font-medium">
               <span><strong className="text-accentCyan font-semibold">Region:</strong> {metadata.region}</span>
               <span><strong className="text-emerald-400 font-semibold">Period:</strong> {metadata.timeframe}</span>
               <span><strong className="text-[#c084fc] font-semibold">Parameters:</strong> {paramsCount}</span>
            </div>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-6">
          {stats.map((stat, idx) => (
            <div 
              key={idx}
              className="bg-[#0A1224] border border-white/5 rounded-2xl p-5 shadow-lg relative overflow-hidden"
            >
              <div className="absolute inset-0 bg-gradient-to-br from-white/5 to-transparent pointer-events-none z-0"></div>
              <div className="relative z-10 flex flex-col h-full justify-between">
                  <div className="text-[11px] font-medium tracking-wide text-textSecondary uppercase mb-3">
                    {stat.label}
                  </div>
                  <div className={`text-[26px] font-semibold tracking-tight leading-none mb-2 truncate ${stat.valueColor}`}>
                    {stat.value}
                  </div>
                  <div className={`text-[10px] uppercase font-medium tracking-wide ${stat.subColor}`}>
                    {stat.subValue}
                  </div>
              </div>
            </div>
          ))}
        </div>
    </div>
  );
}
