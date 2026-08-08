import React, { useState } from 'react';
import { ChevronDown, FileText, Loader2, BarChart2 } from 'lucide-react';

const PARAMETERS = [
  { id: 'temperature', label: 'Temperature' },
  { id: 'salinity', label: 'Salinity' },
  { id: 'ph', label: 'pH Level' },
  { id: 'dissolved_oxygen', label: 'Dissolved Oxygen' },
  { id: 'chlorophyll', label: 'Chlorophyll' },
  { id: 'wave_height', label: 'Wave Height' }
];

const TIME_RANGES = [
  { id: '10', label: 'Last 10 Days' },
  { id: '7', label: 'Last 7 Days' },
  { id: '3', label: 'Last 3 Days' },
  { id: '1', label: 'Last 24 Hours' }
];

export default function ReportConfiguration({ regions, onGenerate, generating }) {
  const [region, setRegion] = useState('Arabian Sea');
  const [reportType, setReportType] = useState('Full Marine Report');
  const [timeframe, setTimeframe] = useState('10');
  
  // Track multiple selected parameters
  const [selectedParams, setSelectedParams] = useState(['temperature', 'salinity', 'wave_height']);

  const handleToggleParam = (id) => {
    setSelectedParams(prev => {
       if (prev.includes(id)) {
           if (prev.length === 1) return prev; // keep at least 1
           return prev.filter(p => p !== id);
       } else {
           return [...prev, id];
       }
    });
  };

  const handleGenerateClick = () => {
     // Prepare start/end ISO strings based on time span
     const end = new Date();
     const start = new Date();
     start.setDate(end.getDate() - parseInt(timeframe));
     
     const timeframeLabel = TIME_RANGES.find(t => t.id === timeframe)?.label || 'Custom';

     onGenerate({
        region,
        reportType,
        timeframeLabel,
        startDate: start.toISOString(),
        endDate: end.toISOString(),
        parameters: selectedParams
     });
  };

  // Sync default region once array loads
  React.useEffect(() => {
     if (regions.length > 0 && !regions.find(r => r.region_name === region)) {
         setRegion(regions[0].region_name);
     }
  }, [regions]);

  return (
    <div className="bg-[#0A1224] border border-white/5 rounded-2xl p-6 shadow-lg h-full flex flex-col">
      <h3 className="text-[15px] font-medium text-accentTeal mb-6 flex items-center gap-2">
         <BarChart2 size={18} />
         Global Report Configuration
      </h3>

      <div className="space-y-6 flex-1">
        
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-4">
            {/* Region Select */}
            <div className="relative">
                <label className="text-[11px] font-medium text-textSecondary mb-2 block uppercase tracking-wider">Ocean / Region</label>
                <div className="relative">
                    <select 
                        value={region}
                        onChange={e => setRegion(e.target.value)}
                        className="w-full bg-[#040D1D] appearance-none border border-white/10 text-sm text-textPrimary py-2.5 pl-4 pr-10 rounded-lg cursor-pointer focus:outline-none focus:border-accentCyan/50 transition-colors"
                    >
                        {regions.map(r => (
                           <option key={r.region_id} value={r.region_name}>{r.region_name}</option>
                        ))}
                    </select>
                    <ChevronDown size={14} className="absolute right-3 top-1/2 -translate-y-1/2 text-textSecondary pointer-events-none" />
                </div>
            </div>

            {/* Report Type Select */}
            <div className="relative">
                <label className="text-[11px] font-medium text-textSecondary mb-2 block uppercase tracking-wider">Report Type</label>
                <div className="relative">
                    <select 
                        value={reportType}
                        onChange={e => setReportType(e.target.value)}
                        className="w-full bg-[#040D1D] appearance-none border border-white/10 text-sm text-textPrimary py-2.5 pl-4 pr-10 rounded-lg cursor-pointer focus:outline-none focus:border-accentCyan/50 transition-colors"
                    >
                        <option value="Full Marine Report">Full Marine Report</option>
                        <option value="Ocean Trends Report">Ocean Trends Report</option>
                        <option value="Custom Analysis">Custom Analysis</option>
                        <option value="Species Report" disabled className="text-gray-600 italic">Species Report (Coming Soon)</option>
                    </select>
                    <ChevronDown size={14} className="absolute right-3 top-1/2 -translate-y-1/2 text-textSecondary pointer-events-none" />
                </div>
            </div>

            {/* Time Range Select */}
            <div className="relative">
                <label className="text-[11px] font-medium text-textSecondary mb-2 block uppercase tracking-wider">Time Range</label>
                <div className="relative">
                    <select 
                        value={timeframe}
                        onChange={e => setTimeframe(e.target.value)}
                        className="w-full bg-[#040D1D] appearance-none border border-white/10 text-sm text-textPrimary py-2.5 pl-4 pr-10 rounded-lg cursor-pointer focus:outline-none focus:border-accentCyan/50 transition-colors"
                    >
                        {TIME_RANGES.map(t => (
                           <option key={t.id} value={t.id}>{t.label}</option>
                        ))}
                    </select>
                    <ChevronDown size={14} className="absolute right-3 top-1/2 -translate-y-1/2 text-textSecondary pointer-events-none" />
                </div>
            </div>
            
            {/* Submit Action wrapped cleanly inside grid mapping elegantly */}
            <div className="flex flex-col justify-end">
                <button 
                  onClick={handleGenerateClick}
                  disabled={generating}
                  className={`w-full flex items-center justify-center gap-2 px-4 py-2.5 rounded-lg text-sm font-semibold transition-all shadow-[0_0_15px_rgba(0,229,255,0.05)] ${generating ? 'bg-accentCyan/5 border border-accentCyan/10 text-accentCyan/50 cursor-not-allowed' : 'bg-accentCyan/10 border border-accentCyan/40 text-accentCyan hover:bg-accentCyan/20 hover:border-accentCyan/60'}`}
                >
                  {generating ? <Loader2 size={16} className="animate-spin" /> : <FileText size={16} />}
                  {generating ? 'Processing AI...' : 'Generate Report'}
                </button>
            </div>
        </div>

        {/* Dynamic Parameter Array mappings */}
        <div>
          <label className="text-[11px] font-medium text-textSecondary mb-3 block uppercase tracking-wider">Select Mathematical Parameters:</label>
          <div className="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-6 gap-3">
             {PARAMETERS.map((param) => {
                const isSelected = selectedParams.includes(param.id);
                return (
                  <label key={param.id} className="flex items-center gap-2 cursor-pointer group p-2 bg-[#040D1D] border border-white/5 rounded-lg hover:bg-white/5 transition-colors">
                    <div className="relative flex items-center justify-center w-[14px] h-[14px]">
                      <input 
                        type="checkbox" 
                        checked={isSelected}
                        onChange={() => handleToggleParam(param.id)}
                        className="peer appearance-none w-full h-full border border-white/30 rounded-sm bg-transparent checked:bg-accentCyan checked:border-accentCyan transition-colors cursor-pointer"
                      />
                      <svg className="absolute w-2.5 h-2.5 text-[#060D1A] opacity-0 peer-checked:opacity-100 pointer-events-none" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round">
                        <polyline points="20 6 9 17 4 12"></polyline>
                      </svg>
                    </div>
                    <span className={`text-[12px] truncate ${isSelected ? 'text-white' : 'text-textSecondary'}`}>{param.label}</span>
                  </label>
                )
             })}
          </div>
        </div>
      </div>

    </div>
  );
}
