import React, { useMemo } from 'react';
import { 
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend
} from 'recharts';

const PARAM_CONFIG = {
  temperature: { label: 'Temperature', unit: '°C', color: '#00E5FF' },
  salinity: { label: 'Salinity', unit: 'PSU', color: '#c084fc' },
  ph: { label: 'pH Level', unit: '', color: '#f43f5e' },
  dissolved_oxygen: { label: 'Dissolved Oxygen', unit: 'mg/L', color: '#3b82f6' },
  chlorophyll: { label: 'Chlorophyll', unit: 'mg/m³', color: '#10b981' },
  wave_height: { label: 'Wave Height', unit: 'm', color: '#0ea5e9' },
};

function formatKey(key) {
   return PARAM_CONFIG[key]?.label || key;
}

const CustomTimelineTooltip = ({ active, payload, label }) => {
  if (active && payload && payload.length) {
    return (
      <div className="bg-panel/95 border border-white/10 p-4 rounded-xl shadow-2xl backdrop-blur-md min-w-[200px]">
        <p className="text-white font-medium mb-3 border-b border-white/10 pb-2">{label}</p>
        <div className="space-y-2">
          {payload.map((entry, index) => {
             const meta = PARAM_CONFIG[entry.dataKey] || { unit: '' };
             return (
               <div key={index} className="flex justify-between items-center text-sm" style={{ color: entry.color }}>
                 <span className="flex items-center gap-2">
                   <span className="w-2 h-2 rounded-full" style={{ backgroundColor: entry.color }}></span>
                   {entry.name}:
                 </span>
                 <span className="font-semibold text-white ml-4">
                   {entry.value !== undefined && entry.value !== null ? Number(entry.value).toFixed(2) : 'N/A'}{' '}
                   <span className="text-[10px] text-white/50">{meta.unit}</span>
                 </span>
               </div>
             );
          })}
        </div>
      </div>
    );
  }
  return null;
};

export default function ComparisonLineChart({ data, parameterX, parameterY, loading, error, hasObservations, selectedRegion }) {
  
  const parsedData = useMemo(() => {
     if (!data || data.length === 0) return [];
     return data.map(item => {
         let hr = 'N/A';
         try {
           const d = new Date(item.timestamp);
           hr = d.toLocaleDateString('en-US', { month: 'short', day: 'numeric', hour: '2-digit' });
         } catch(e){}
         return {
           ...item,
           formattedTime: hr
         };
     });
  }, [data]);

  if (loading) {
    return <div className="h-[500px] flex items-center justify-center text-textSecondary bg-panel/30 border border-white/5 rounded-2xl w-full">Analyzing marine observations...</div>;
  }
  
  if (error) {
    return <div className="h-[500px] flex items-center justify-center text-red-400 bg-red-900/10 border border-red-500/20 rounded-2xl w-full">Failed to load analytical endpoints.</div>;
  }

  if (!hasObservations) {
    return (
      <div className="h-[500px] flex flex-col items-center justify-center bg-panel/30 border border-white/5 rounded-2xl w-full relative overflow-hidden group">
         <div className="absolute inset-0 bg-gradient-to-br from-blue-900/5 to-purple-900/5 group-hover:scale-105 transition-transform duration-700"></div>
         <span className="text-xl font-medium text-white/80 mb-2 z-10 text-center">No observations available<br/>for {selectedRegion}</span>
         <span className="text-textSecondary text-sm z-10">Try selecting another region from the top right.</span>
      </div>
    );
  }

  if (parsedData.length === 0) {
    return <div className="h-[500px] flex items-center justify-center text-textSecondary bg-panel/30 border border-white/5 rounded-2xl w-full">Insufficient temporal alignment values to map series.</div>;
  }

  const metaX = PARAM_CONFIG[parameterX] || { color: '#ffffff', label: parameterX, unit: '' };
  const metaY = PARAM_CONFIG[parameterY] || { color: '#ffffff', label: parameterY, unit: '' };

  const gridStyle = { stroke: "#ffffff08", strokeDasharray: "4 4", vertical: false };
  const axisTextStyle = { fill: '#6B829E', fontSize: 11, fontWeight: 500 };

  return (
    <div className="bg-panel border border-white/5 rounded-2xl p-6 shadow-xl relative w-full h-[550px] flex flex-col transition-all hover:bg-panel/90 text-center md:text-left">
        <div className="mb-4">
           <h3 className="text-lg font-medium tracking-wide mb-1 flex items-center gap-2">
             <span style={{ color: metaX.color }}>{metaX.label}</span>
             <span className="text-textSecondary/50">&</span>
             <span style={{ color: metaY.color }}>{metaY.label}</span>
           </h3>
           <p className="text-xs text-textSecondary">Temporal chronological correlation bounded natively over region</p>
        </div>

        <div className="flex-1 w-full relative min-h-0 pt-4 pb-2">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={parsedData} margin={{ top: 10, right: 10, bottom: 5, left: 10 }}>
                <CartesianGrid {...gridStyle} />
                <XAxis 
                  dataKey="formattedTime" 
                  tick={axisTextStyle}
                  tickLine={false} 
                  axisLine={false}
                  minTickGap={60}
                />
                
                {/* Left Axis for Parameter X */}
                <YAxis 
                   yAxisId="left"
                   type="number" 
                   tick={axisTextStyle}
                   tickLine={false} 
                   axisLine={false}
                   domain={['auto', 'auto']}
                   label={{ value: `${metaX.label} (${metaX.unit})`, angle: -90, position: 'insideLeft', offset: -5, fill: '#6B829E', fontSize: 12, fontWeight: 500 }} 
                />
                
                {/* Right Axis for Parameter Y */}
                <YAxis 
                   yAxisId="right"
                   orientation="right"
                   type="number" 
                   tick={axisTextStyle}
                   tickLine={false} 
                   axisLine={false}
                   domain={['auto', 'auto']}
                   label={{ value: `${metaY.label} (${metaY.unit})`, angle: -90, position: 'insideRight', offset: -5, fill: '#6B829E', fontSize: 12, fontWeight: 500 }} 
                />

                <Tooltip content={<CustomTimelineTooltip />} cursor={{ stroke: '#ffffff10', strokeWidth: 40 }} />
                <Legend iconType="circle" wrapperStyle={{ fontSize: '12px', color: '#6B829E', paddingTop: '15px' }} />
                
                <Line 
                   yAxisId="left"
                   type="monotone" 
                   dataKey={parameterX} 
                   name={metaX.label}
                   stroke={metaX.color} 
                   strokeWidth={3}
                   dot={false}
                   activeDot={{ r: 6, fill: '#fff', stroke: metaX.color, strokeWidth: 2 }}
                />
                <Line 
                   yAxisId="right"
                   type="monotone" 
                   dataKey={parameterY} 
                   name={metaY.label}
                   stroke={metaY.color} 
                   strokeWidth={3}
                   dot={false}
                   activeDot={{ r: 6, fill: '#fff', stroke: metaY.color, strokeWidth: 2 }}
                />
              </LineChart>
            </ResponsiveContainer>
        </div>
    </div>
  );
}
