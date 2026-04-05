import React from 'react';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, ResponsiveContainer } from 'recharts';

const data = [
  { month: 'Jan', value: 45 },
  { month: 'Feb', value: 52 },
  { month: 'Mar', value: 65 },
  { month: 'Apr', value: 71 },
  { month: 'May', value: 78 },
  { month: 'Jun', value: 85 }
];

export default function TrendSnapshot() {
  return (
    <div className="bg-[#0A1224] border border-white/5 rounded-2xl p-6 shadow-lg flex flex-col min-h-[280px]">
      <h3 className="text-[13px] font-semibold text-accentTeal mb-6">6-Month Trend Snapshot</h3>
      
      <div className="flex-1 w-full h-[200px]">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={data} margin={{ top: 10, right: 0, left: -20, bottom: 0 }}>
            <defs>
              <linearGradient id="colorValue" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#00E5FF" stopOpacity={0.3}/>
                <stop offset="95%" stopColor="#00E5FF" stopOpacity={0}/>
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="#ffffff" strokeOpacity={0.05} vertical={false} />
            <XAxis 
              dataKey="month" 
              tick={{ fill: '#9CC7E6', fontSize: 11 }}
              tickLine={false}
              axisLine={{ stroke: '#ffffff', strokeOpacity: 0.1 }}
            />
            <YAxis 
              domain={[0, 100]} 
              ticks={[0, 25, 50, 75, 100]}
              tick={{ fill: '#9CC7E6', fontSize: 11 }}
              tickLine={false}
              axisLine={false}
            />
            <Area 
              type="monotone" 
              dataKey="value" 
              stroke="#00E5FF" 
              strokeWidth={2}
              fillOpacity={1} 
              fill="url(#colorValue)" 
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
