import React from 'react';
import { ScatterChart, Scatter, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

const data = [
  { temp: 18, abundance: 42 },
  { temp: 19, abundance: 48 },
  { temp: 19.5, abundance: 55 },
  { temp: 20.4, abundance: 62 },
  { temp: 21.4, abundance: 71 },
  { temp: 22.4, abundance: 78 },
  { temp: 23.4, abundance: 85 },
  { temp: 25.0, abundance: 92 },
  { temp: 25.9, abundance: 88 },
  { temp: 26.6, abundance: 81 },
  { temp: 27.5, abundance: 73 },
  { temp: 28.5, abundance: 65 }
];

const CustomTooltip = ({ active, payload }) => {
  if (active && payload && payload.length) {
    return (
      <div className="bg-[#0A1224] border border-white/10 shadow-xl rounded-lg p-3 text-xs">
        <p className="text-textSecondary mb-1">Temp: <span className="text-textPrimary font-medium">{payload[0].payload.temp}°C</span></p>
        <p className="text-accentCyan font-medium">Abundance: {payload[0].payload.abundance}</p>
      </div>
    );
  }
  return null;
};

export default function AbundanceScatterChart() {
  return (
    <div className="bg-[#0A1224] border border-white/5 rounded-2xl p-6 shadow-lg flex flex-col h-full">
      <h3 className="text-[15px] font-medium text-accentTeal mb-6">Temperature vs Species Abundance</h3>
      
      <div className="flex-1 w-full min-h-[300px]">
        <ResponsiveContainer width="100%" height="100%">
          <ScatterChart margin={{ top: 10, right: 20, bottom: 20, left: -10 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#ffffff" strokeOpacity={0.05} vertical={false} />
            <XAxis 
              type="number" 
              dataKey="temp" 
              name="Temperature" 
              domain={[17, 30]} 
              tick={{ fill: '#9CC7E6', fontSize: 11 }}
              tickLine={false}
              axisLine={{ stroke: '#ffffff', strokeOpacity: 0.1 }}
              label={{ value: 'Temperature (°C)', position: 'insideBottom', offset: -15, fill: '#9CC7E6', fontSize: 11 }}
            />
            <YAxis 
              type="number" 
              dataKey="abundance" 
              name="Abundance" 
              domain={[0, 100]} 
              tick={{ fill: '#9CC7E6', fontSize: 11 }}
              tickLine={false}
              axisLine={false}
              label={{ value: 'Abundance', angle: -90, position: 'insideLeft', fill: '#9CC7E6', fontSize: 11, offset: 15 }}
            />
            <Tooltip content={<CustomTooltip />} cursor={{ strokeDasharray: '3 3', stroke: '#ffffff', strokeOpacity: 0.2 }} />
            <Scatter name="Species" data={data} fill="#00E5FF" />
          </ScatterChart>
        </ResponsiveContainer>
      </div>

      <div className="mt-4 bg-[#060D1A]/50 border border-accentTeal/20 rounded-xl p-4">
        <h4 className="text-[11px] font-semibold text-accentTeal uppercase tracking-wider mb-1.5">Analysis Result</h4>
        <p className="text-xs text-textSecondary leading-relaxed">
          Strong positive correlation (r = 0.82) observed between water temperature and species abundance in the 20-25°C range. Optimal temperature appears to be 24-25°C.
        </p>
      </div>
    </div>
  );
}
