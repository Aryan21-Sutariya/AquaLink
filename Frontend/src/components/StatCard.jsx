import React from 'react';

const StatCard = ({ title, value, subtext, subtextColor, icon: Icon, iconBg, valueColor }) => (
  <div className="glass-panel p-6 rounded-2xl flex flex-col gap-2 card-hover relative overflow-hidden group">
    <div className="absolute top-0 right-0 w-32 h-32 bg-white/5 rounded-full blur-3xl -mr-10 -mt-10 group-hover:bg-white/10 transition-colors"></div>
    <div className="flex justify-between items-start z-10">
      <span className="text-sm text-textSecondary font-medium">{title}</span>
      <div className={`p-2 rounded-xl ${iconBg}`}>
        <Icon size={20} className="text-white opacity-90" />
      </div>
    </div>
    <div className={`text-4xl font-bold mt-2 ${valueColor} z-10`}>
      {value}
    </div>
    <div className={`text-xs mt-1 ${subtextColor} font-medium tracking-wide z-10`}>
      {subtext}
    </div>
  </div>
);

export default StatCard;
