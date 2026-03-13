import React from 'react';
import { Thermometer, Droplets, Waves, MapPin } from 'lucide-react';

const stats = [
  {
    label: 'Surface Temperature',
    value: '24.8°C',
    subValue: '+1.2° from avg',
    icon: Thermometer,
    valueColor: 'text-rose-400',
    iconBg: 'bg-rose-500/10 text-rose-400',
  },
  {
    label: 'Salinity',
    value: '35.2 PSU',
    subValue: 'Within normal range',
    icon: Droplets,
    valueColor: 'text-blue-400',
    iconBg: 'bg-blue-500/10 text-blue-400',
  },
  {
    label: 'Wave Height',
    value: '1.8m',
    subValue: 'Moderate conditions',
    icon: Waves,
    valueColor: 'text-teal-400',
    iconBg: 'bg-teal-500/10 text-teal-400',
  },
  {
    label: 'Active Stations',
    value: '156',
    subValue: '98% operational',
    icon: MapPin,
    valueColor: 'text-emerald-400',
    iconBg: 'bg-purple-500/10 text-purple-400',
  }
];

export default function StatCards() {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
      {stats.map((stat, idx) => {
        const Icon = stat.icon;
        return (
          <div 
            key={idx}
            className="bg-[#0A1224] border border-white/5 rounded-2xl p-6 transition-transform duration-300 hover:scale-[1.02] flex flex-col justify-between"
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
              <div className="text-xs text-textSecondary/70">
                {stat.subValue}
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
}
