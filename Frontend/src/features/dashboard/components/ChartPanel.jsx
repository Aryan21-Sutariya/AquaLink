import React from 'react';
import { 
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer 
} from 'recharts';

const data1 = [
  { month: 'Jan', salinity: 34.0, prev: 33 },
  { month: 'Feb', salinity: 34.2, prev: 33.5 },
  { month: 'Mar', salinity: 34.5, prev: 34 },
  { month: 'Apr', salinity: 34.9, prev: 34.2 },
  { month: 'May', salinity: 35.1, prev: 34.8 },
  { month: 'Jun', salinity: 35.5, prev: 35 },
  { month: 'Jul', salinity: 35.6, prev: 35.1 },
  { month: 'Aug', salinity: 35.4, prev: 35.2 },
  { month: 'Sep', salinity: 35.0, prev: 34.9 },
  { month: 'Oct', salinity: 34.8, prev: 34.5 },
  { month: 'Nov', salinity: 34.2, prev: 34 },
  { month: 'Dec', salinity: 34.0, prev: 33.8 }
];

const data2 = [
  { month: 'Jan', chlorophyll: 1.8, do: 8.5 },
  { month: 'Feb', chlorophyll: 2.1, do: 8.7 },
  { month: 'Mar', chlorophyll: 3.2, do: 8.9 },
  { month: 'Apr', chlorophyll: 4.5, do: 9.2 },
  { month: 'May', chlorophyll: 6.2, do: 9.5 },
  { month: 'Jun', chlorophyll: 7.8, do: 9.3 },
  { month: 'Jul', chlorophyll: 8.1, do: 9.0 },
  { month: 'Aug', chlorophyll: 7.5, do: 8.8 },
  { month: 'Sep', chlorophyll: 5.4, do: 8.9 },
  { month: 'Oct', chlorophyll: 3.8, do: 9.1 },
  { month: 'Nov', chlorophyll: 2.4, do: 8.8 },
  { month: 'Dec', chlorophyll: 1.9, do: 8.6 }
];

const CustomTooltip = ({ active, payload, label }) => {
  if (active && payload && payload.length) {
    return (
      <div className="bg-panel/95 border border-white/10 p-3 rounded-lg shadow-xl backdrop-blur-md">
        <p className="text-white font-medium mb-2">{label}</p>
        {payload.map((entry, index) => (
          <p key={index} className="text-sm flex items-center gap-2 mt-1" style={{ color: entry.color }}>
            <span className="w-2 h-2 rounded-full" style={{ backgroundColor: entry.color }}></span>
            {entry.name}: <span className="font-semibold text-white ml-1">{entry.value}</span>
          </p>
        ))}
      </div>
    );
  }
  return null;
};

export default function ChartPanel() {
  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 relative z-10">
      
      {/* Chart 1 */}
      <div className="glass-panel rounded-2xl p-6 h-[400px]">
        <h3 className="text-lg font-medium text-blue-400 mb-6 font-semibold">Temperature vs Salinity</h3>
        <ResponsiveContainer width="100%" height="85%">
          <LineChart data={data1} margin={{ top: 5, right: 30, left: -20, bottom: 5 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#ffffff15" vertical={true} />
            <XAxis dataKey="month" stroke="#9CC7E6" fontSize={12} tickLine={false} axisLine={false} />
            <YAxis 
              stroke="#9CC7E6" 
              fontSize={12} 
              tickLine={false} 
              axisLine={false} 
              domain={[9, 36]}
              ticks={[9, 18, 27, 36]}
              label={{ value: 'Salinity (PSU)', angle: -90, position: 'insideLeft', fill: '#9CC7E6', fontSize: 12 }} 
            />
            <Tooltip content={<CustomTooltip />} />
            <Line 
              type="monotone" 
              dataKey="salinity" 
              name="Salinity" 
              stroke="#00E5FF" 
              strokeWidth={3}
              dot={{ r: 4, fill: '#00E5FF', strokeWidth: 2, stroke: '#06142B' }}
              activeDot={{ r: 6, fill: '#fff', stroke: '#00E5FF', strokeWidth: 2 }}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Chart 2 */}
      <div className="glass-panel rounded-2xl p-6 h-[400px]">
        <h3 className="text-lg font-medium text-teal-400 mb-6 font-semibold">Chlorophyll vs Dissolved Oxygen</h3>
        <ResponsiveContainer width="100%" height="85%">
          <LineChart data={data2} margin={{ top: 5, right: -10, left: -20, bottom: 5 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#ffffff15" vertical={true} />
            <XAxis dataKey="month" stroke="#9CC7E6" fontSize={12} tickLine={false} axisLine={false} />
            
            {/* Left YAxis */}
            <YAxis 
              yAxisId="left" 
              stroke="#00D1B2" 
              fontSize={12} 
              tickLine={false} 
              axisLine={false}
              domain={[0, 8]}
              ticks={[0, 2, 4, 6, 8]} 
            />
            
            {/* Right YAxis */}
            <YAxis 
              yAxisId="right" 
              orientation="right" 
              stroke="#60A5FA" 
              fontSize={12} 
              tickLine={false} 
              axisLine={false}
              domain={[0, 12]}
              ticks={[0, 3, 6, 9, 12]} 
            />
            
            <Tooltip content={<CustomTooltip />} />
            
            <Line 
              yAxisId="left"
              type="monotone" 
              dataKey="chlorophyll" 
              name="Chlorophyll (mg/m³)" 
              stroke="#00D1B2" 
              strokeWidth={3}
              dot={{ r: 4, fill: '#00D1B2', strokeWidth: 2, stroke: '#06142B' }}
              activeDot={{ r: 6, fill: '#fff', stroke: '#00D1B2', strokeWidth: 2 }}
            />
            
            <Line 
              yAxisId="right"
              type="monotone" 
              dataKey="do" 
              name="DO (mg/L)" 
              stroke="#60A5FA" 
              strokeWidth={3}
              dot={{ r: 4, fill: '#60A5FA', strokeWidth: 2, stroke: '#06142B' }}
              activeDot={{ r: 6, fill: '#fff', stroke: '#60A5FA', strokeWidth: 2 }}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>

    </div>
  );
}
