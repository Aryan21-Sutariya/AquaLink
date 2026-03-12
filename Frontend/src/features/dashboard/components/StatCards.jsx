import React from 'react';
import { Activity, Fish, Droplet, MapPin } from 'lucide-react';
import StatCard from '../../../components/StatCard';

export default function StatCards() {
  const cards = [
    {
      title: 'Active Datasets',
      value: '1,247',
      subtext: '+12% from last month',
      subtextColor: 'text-emerald-400',
      icon: Activity,
      iconBg: 'bg-cyan-500/20',
      valueColor: 'text-cyan-400'
    },
    {
      title: 'Species Identified',
      value: '342',
      subtext: '+8 new species',
      subtextColor: 'text-emerald-400',
      icon: Fish,
      iconBg: 'bg-teal-500/20',
      valueColor: 'text-teal-400'
    },
    {
      title: 'Oceanographic Parameters',
      value: '23',
      subtext: 'Real-time monitoring',
      subtextColor: 'text-textSecondary',
      icon: Droplet,
      iconBg: 'bg-blue-500/20',
      valueColor: 'text-blue-400'
    },
    {
      title: 'Monitoring Stations',
      value: '156',
      subtext: '98% operational',
      subtextColor: 'text-emerald-400',
      icon: MapPin,
      iconBg: 'bg-indigo-500/20',
      valueColor: 'text-indigo-400'
    }
  ];

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
      {cards.map((card, idx) => (
        <StatCard key={idx} {...card} />
      ))}
    </div>
  );
}
