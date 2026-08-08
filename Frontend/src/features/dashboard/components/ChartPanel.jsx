import React, { useMemo } from 'react';
import { 
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend
} from 'recharts';

function processTimelineData(data) {
  if (!data || data.length === 0) return [];
  // Sort chronologically and format dates properly
  return [...data]
    .sort((a, b) => new Date(a.timestamp) - new Date(b.timestamp))
    .map(item => {
      const dt = new Date(item.timestamp);
      return {
        ...item,
        timeLabel: dt.toLocaleDateString('en-US', { month: 'short', day: 'numeric', hour: '2-digit' })
      };
    });
}

const CustomTimelineTooltip = ({ active, payload, label }) => {
  if (active && payload && payload.length) {
    return (
      <div className="bg-panel/95 border border-white/10 p-3 rounded-lg shadow-xl backdrop-blur-md">
        <p className="text-white font-medium mb-2">{label}</p>
        {payload.map((entry, index) => (
          <p key={index} className="text-sm flex items-center mt-1" style={{ color: entry.color }}>
            <span className="w-2 h-2 rounded-full mr-2" style={{ backgroundColor: entry.color }}></span>
            {entry.name}: <span className="font-semibold text-white ml-1">{entry.value !== undefined && entry.value !== null ? Number(entry.value).toFixed(2) : 'N/A'}</span>
          </p>
        ))}
      </div>
    );
  }
  return null;
};

export default function ChartPanel({ chart1Data, chart2Data, loading, error }) {
  if (loading) {
    return <div className="h-[400px] flex items-center justify-center text-textSecondary bg-panel/30 border border-white/5 rounded-2xl">Loading timeline metrics...</div>;
  }
  
  if (error) {
    return <div className="h-[400px] flex items-center justify-center text-red-400 bg-red-900/10 border border-red-500/20 rounded-2xl">Failed to load chart metrics.</div>;
  }

  const hasData1 = chart1Data && chart1Data.length > 0;
  const hasData2 = chart2Data && chart2Data.length > 0;

  const data1 = useMemo(() => processTimelineData(chart1Data), [chart1Data]);
  const data2 = useMemo(() => processTimelineData(chart2Data), [chart2Data]);

  // Common styling configs
  const gridStyle = { stroke: "#ffffff10", strokeDasharray: "3 3", vertical: false };
  const axisTextStyle = { fill: '#6B829E', fontSize: 11, fontWeight: 500 };
  const labelStyle = { fill: '#6B829E', fontSize: 12, fontWeight: 500 };

  return (
    <div className="grid grid-cols-1 xl:grid-cols-2 gap-6 relative z-10 w-full">
      
      {/* CHART 1: Temperature & Salinity Timeline */}
      <div className="glass-panel border border-white/5 rounded-2xl p-5 h-[420px] flex flex-col relative bg-[#061226]/80 backdrop-blur-xl transition-all hover:bg-[#061226]/95">
        <div className="flex justify-between items-start mb-4">
          <div>
            <h3 className="text-lg font-medium text-[#00E5FF] tracking-wide mb-1">Temperature & Salinity Trend</h3>
            <p className="text-xs text-textSecondary font-medium">Historical correlation mapping over time</p>
          </div>
        </div>

        {hasData1 ? (
          <div className="flex-1 w-full h-full min-h-0 pt-2">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={data1} margin={{ top: 10, right: 10, bottom: 5, left: 10 }}>
                <CartesianGrid {...gridStyle} />
                <XAxis 
                  dataKey="timeLabel" 
                  tick={axisTextStyle}
                  tickLine={false} 
                  axisLine={false}
                  minTickGap={40}
                />
                
                {/* Left Axis for Salinity */}
                <YAxis 
                   yAxisId="left"
                   type="number" 
                   tick={axisTextStyle}
                   tickLine={false} 
                   axisLine={false}
                   domain={['auto', 'auto']}
                   label={{ value: 'Salinity (PSU)', angle: -90, position: 'insideLeft', offset: -10, ...labelStyle }} 
                />
                
                {/* Right Axis for Temperature */}
                <YAxis 
                   yAxisId="right"
                   orientation="right"
                   type="number" 
                   tick={axisTextStyle}
                   tickLine={false} 
                   axisLine={false}
                   domain={['auto', 'auto']}
                   label={{ value: 'Temperature (°C)', angle: -90, position: 'insideRight', offset: -10, ...labelStyle }} 
                />

                <Tooltip content={<CustomTimelineTooltip />} />
                <Legend iconType="circle" wrapperStyle={{ fontSize: '11px', color: '#6B829E', paddingTop: '10px' }} />
                
                <Line 
                   yAxisId="left"
                   type="monotone" 
                   dataKey="salinity" 
                   name="Salinity"
                   stroke="#9CC7E6" 
                   strokeWidth={3}
                   dot={false}
                   activeDot={{ r: 6, fill: '#fff', stroke: '#9CC7E6', strokeWidth: 2 }}
                />
                <Line 
                   yAxisId="right"
                   type="monotone" 
                   dataKey="temperature" 
                   name="Temperature"
                   stroke="#00E5FF" 
                   strokeWidth={3}
                   dot={false}
                   activeDot={{ r: 6, fill: '#fff', stroke: '#00E5FF', strokeWidth: 2 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        ) : (
           <div className="flex-1 flex items-center justify-center text-textSecondary text-sm">Insufficient data points</div>
        )}
      </div>

      {/* CHART 2: Chlorophyll & DO Timeline */}
      <div className="glass-panel border border-white/5 rounded-2xl p-5 h-[420px] flex flex-col relative bg-[#061226]/80 backdrop-blur-xl transition-all hover:bg-[#061226]/95">
        <div className="flex justify-between items-start mb-4">
          <div>
            <h3 className="text-lg font-medium text-[#00D1B2] tracking-wide mb-1">Chlorophyll & Dissolved Oxygen</h3>
            <p className="text-xs text-textSecondary font-medium">Ecological stability mapping over time</p>
          </div>
        </div>

        {hasData2 ? (
          <div className="flex-1 w-full h-full min-h-0 pt-2">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={data2} margin={{ top: 10, right: 10, bottom: 5, left: 10 }}>
                <CartesianGrid {...gridStyle} />
                <XAxis 
                  dataKey="timeLabel" 
                  tick={axisTextStyle}
                  tickLine={false} 
                  axisLine={false}
                  minTickGap={40}
                />
                
                {/* Left Axis for DO */}
                <YAxis 
                   yAxisId="left"
                   type="number" 
                   tick={axisTextStyle}
                   tickLine={false} 
                   axisLine={false}
                   domain={['auto', 'auto']}
                   label={{ value: 'Dissolved Oxygen (mg/L)', angle: -90, position: 'insideLeft', offset: -10, ...labelStyle }} 
                />
                
                {/* Right Axis for Chlorophyll */}
                <YAxis 
                   yAxisId="right"
                   orientation="right"
                   type="number" 
                   tick={axisTextStyle}
                   tickLine={false} 
                   axisLine={false}
                   domain={['auto', 'auto']}
                   label={{ value: 'Chlorophyll (mg/m³)', angle: -90, position: 'insideRight', offset: -10, ...labelStyle }} 
                />

                <Tooltip content={<CustomTimelineTooltip />} />
                <Legend iconType="circle" wrapperStyle={{ fontSize: '11px', color: '#6B829E', paddingTop: '10px' }} />
                
                <Line 
                   yAxisId="left"
                   type="monotone" 
                   dataKey="dissolved_oxygen" 
                   name="Dissolved Oxygen"
                   stroke="#9CC7E6" 
                   strokeWidth={3}
                   dot={false}
                   activeDot={{ r: 6, fill: '#fff', stroke: '#9CC7E6', strokeWidth: 2 }}
                />
                <Line 
                   yAxisId="right"
                   type="monotone" 
                   dataKey="chlorophyll" 
                   name="Chlorophyll"
                   stroke="#00D1B2" 
                   strokeWidth={3}
                   dot={false}
                   activeDot={{ r: 6, fill: '#fff', stroke: '#00D1B2', strokeWidth: 2 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        ) : (
           <div className="flex-1 flex items-center justify-center text-textSecondary text-sm">Insufficient data points</div>
        )}
      </div>

    </div>
  );
}
