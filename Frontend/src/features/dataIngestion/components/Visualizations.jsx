import React, { useState } from 'react';
import { BarChart2 } from 'lucide-react';
import { API_BASE_URL } from '../../../config/api';

const API_BASE = API_BASE_URL;

export default function Visualizations({ result }) {
  if (!result || !result.visualization_result || !result.visualization_result.visualizations) return null;

  const visResult = result.visualization_result;
  const charts = visResult.visualizations;

  if (charts.length === 0) return null;

  return (
    <div className="glass-panel p-6 rounded-2xl animate-in fade-in slide-in-from-bottom-4 duration-500 mt-6">
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-accentCyan font-medium flex items-center gap-2">
          <BarChart2 size={18} className="text-accentCyan" />
          Data Visualizations
        </h3>
        <span className="text-xs text-textSecondary bg-white/5 px-2 py-1 rounded">
          {charts.length} Generated
        </span>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        {charts.map((chart, idx) => (
          <VisualizationCard key={idx} chart={chart} />
        ))}
      </div>
    </div>
  );
}

function VisualizationCard({ chart }) {
  const [imageError, setImageError] = useState(false);

  // Construct absolute URL
  const absoluteUrl = chart.image_url ? `${API_BASE}${chart.image_url}` : '';
  const base64Src = chart.image_base64 ? `data:${chart.mime_type || 'image/png'};base64,${chart.image_base64}` : '';

  // Determine final source
  const src = (absoluteUrl && !imageError) ? absoluteUrl : base64Src;

  return (
    <div className="bg-[#06142B]/80 rounded-xl overflow-hidden border border-white/5 flex flex-col h-full">
      <div className="p-4 border-b border-white/5 flex justify-between items-start">
        <div>
          <h4 className="text-white font-medium text-sm mb-1">{chart.title}</h4>
          <p className="text-xs text-textSecondary">{chart.description}</p>
        </div>
        <span className="text-[10px] text-accentCyan/80 bg-accentCyan/10 px-2 py-0.5 rounded-sm uppercase tracking-wider whitespace-nowrap ml-2">
          {chart.module}
        </span>
      </div>
      
      <div className="p-4 flex-1 flex justify-center items-center bg-black/40 min-h-[300px]">
        {src ? (
          <img 
            src={src} 
            alt={chart.title} 
            className="max-w-full max-h-[400px] object-contain rounded"
            onError={() => setImageError(true)}
          />
        ) : (
          <div className="text-sm text-textSecondary">Visualization image unavailable</div>
        )}
      </div>

      <div className="bg-black/20 p-3 flex justify-between items-center text-xs text-textSecondary">
        <span>Columns: {chart.source_columns.join(', ')}</span>
        <span>{chart.observation_count.toLocaleString()} observations</span>
      </div>
    </div>
  );
}
