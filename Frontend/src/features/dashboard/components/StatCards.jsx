import React from 'react';
import { Activity, Droplet, MapPin, AlertTriangle } from 'lucide-react';
import StatCard from '../../../components/StatCard';

export default function StatCards({ latestData, stationCount, selectedRegion, loading, error }) {
  if (loading) {
    return <div className="h-32 flex items-center justify-center text-textSecondary bg-panel/30 border border-white/5 rounded-2xl">Loading...</div>;
  }
  if (error) {
    return (
      <div className="h-32 flex items-center justify-center text-red-400 bg-red-900/10 border border-red-500/20 rounded-2xl">
        Failed to load analytical metrics.
      </div>
    );
  }

  // Wave condition calculator
  let waveCondition = 'Unknown';
  let waveHeightStr = 'N/A';
  let waveColor = 'text-textSecondary';
  let waveBg = 'bg-gray-500/20';

  if (latestData && latestData.wave_height !== null && latestData.wave_height !== undefined) {
      const h = latestData.wave_height;
      waveHeightStr = `${h.toFixed(2)} m`;
      
      if (h < 1.5) {
          waveCondition = 'Calm';
          waveColor = 'text-cyan-400';
          waveBg = 'bg-cyan-500/20';
      } else if (h >= 1.5 && h <= 2.5) {
          waveCondition = 'Moderate';
          waveColor = 'text-emerald-400';
          waveBg = 'bg-emerald-500/20';
      } else if (h > 2.5 && h <= 4.0) {
          waveCondition = 'High';
          waveColor = 'text-amber-400';
          waveBg = 'bg-amber-500/20';
      } else {
          waveCondition = 'Severe';
          waveColor = 'text-red-400';
          waveBg = 'bg-red-500/20';
      }
  }

  const tempStr = latestData?.temperature !== undefined && latestData?.temperature !== null
      ? `${latestData.temperature.toFixed(1)}°C` 
      : 'N/A';

  const cards = [
    {
      title: 'Wave Alert',
      value: waveCondition,
      subtext: waveHeightStr,
      subtextColor: 'text-textSecondary',
      icon: AlertTriangle,
      iconBg: waveBg,
      valueColor: waveColor
    },
    {
      title: 'Live Temperature',
      value: tempStr,
      subtext: selectedRegion || 'Local coordinates',
      subtextColor: 'text-textSecondary',
      icon: Droplet,
      iconBg: 'bg-blue-500/20',
      valueColor: 'text-blue-400'
    },
    {
      title: 'Monitoring Stations',
      value: stationCount !== undefined ? stationCount.toString() : '0',
      subtext: 'Active locations sampling',
      subtextColor: 'text-emerald-400',
      icon: MapPin,
      iconBg: 'bg-indigo-500/20',
      valueColor: 'text-indigo-400'
    }
  ];

  return (
    <div className="grid grid-cols-1 sm:grid-cols-3 gap-6">
      {cards.map((card, idx) => (
        <StatCard key={idx} {...card} />
      ))}
    </div>
  );
}
