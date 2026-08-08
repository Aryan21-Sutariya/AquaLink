import React from 'react';
import { Thermometer, Droplets, Waves, MapPin } from 'lucide-react';

export default function StatCards({ latestData, stationCount, selectedRegion, loading }) {
  if (loading) {
     return <div className="h-[120px] bg-panel/30 border border-white/5 rounded-2xl flex items-center justify-center text-textSecondary">Loading marine metrics...</div>;
  }

  let waveCondition = 'Unknown';
  let waveHeightStr = 'N/A';
  let waveColor = 'text-textSecondary';
  let waveBg = 'bg-gray-500/10 text-gray-400';

  let waveLabel = 'Wave Height';

  if (latestData && latestData.wave_height !== null && latestData.wave_height !== undefined) {
      const h = latestData.wave_height;
      waveHeightStr = `${h.toFixed(2)}m`;
      
      if (h < 1.5) {
          waveCondition = 'Calm conditions';
          waveColor = 'text-cyan-400';
          waveBg = 'bg-cyan-500/10 text-cyan-400';
      } else if (h >= 1.5 && h <= 2.5) {
          waveCondition = 'Moderate conditions';
          waveColor = 'text-emerald-400';
          waveBg = 'bg-emerald-500/10 text-emerald-400';
      } else if (h > 2.5 && h <= 4.0) {
          waveCondition = 'High conditions';
          waveColor = 'text-amber-400';
          waveBg = 'bg-amber-500/10 text-amber-400';
      } else {
          waveCondition = 'Severe conditions';
          waveColor = 'text-red-400';
          waveBg = 'bg-red-500/10 text-red-400';
      }
  }

  const stats = [
    {
      label: 'Surface Temperature',
      value: latestData?.temperature ? `${latestData.temperature.toFixed(1)}°C` : 'N/A',
      subValue: selectedRegion || 'Local Area',
      icon: Thermometer,
      valueColor: 'text-rose-400',
      iconBg: 'bg-rose-500/10 text-rose-400',
    },
    {
      label: 'Salinity',
      value: latestData?.salinity ? `${latestData.salinity.toFixed(1)} PSU` : 'N/A',
      subValue: 'Marine salt content',
      icon: Droplets,
      valueColor: 'text-blue-400',
      iconBg: 'bg-blue-500/10 text-blue-400',
    },
    {
      label: waveLabel,
      value: waveHeightStr,
      subValue: waveCondition,
      icon: Waves,
      valueColor: waveColor,
      iconBg: waveBg,
    },
    {
      label: 'Monitoring Stations',
      value: stationCount !== undefined ? stationCount.toString() : '0',
      subValue: 'Available sampling points',
      icon: MapPin,
      valueColor: 'text-indigo-400',
      iconBg: 'bg-indigo-500/10 text-indigo-400',
    }
  ];

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
      {stats.map((stat, idx) => {
        const Icon = stat.icon;
        return (
          <div 
            key={idx}
            className="bg-panel border border-white/5 rounded-2xl p-6 transition-transform duration-300 hover:scale-[1.02] flex flex-col justify-between shadow-lg"
          >
            <div className="flex items-center gap-3 mb-4">
              <div className={`w-8 h-8 rounded-lg shrink-0 flex items-center justify-center ${stat.iconBg}`}>
                <Icon size={18} />
              </div>
              <span className="text-sm font-medium text-textSecondary">{stat.label}</span>
            </div>

            <div className="space-y-1">
              <div className={`text-3xl font-light ${stat.valueColor}`}>
                {stat.value}
              </div>
              <div className="text-xs text-textSecondary/70 font-medium">
                {stat.subValue}
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
}
