import React from 'react';
import { ChevronDown, FileText } from 'lucide-react';

const checkboxItemsLeft = [
  { label: 'Oceanographic Data', checked: true },
  { label: 'Spatial Mapping', checked: true },
  { label: 'Trend Analysis', checked: true }
];

const checkboxItemsRight = [
  { label: 'Species Analysis', checked: true },
  { label: 'Correlations', checked: false },
  { label: 'Recommendations', checked: false }
];

export default function ReportConfiguration() {
  return (
    <div className="bg-[#0A1224] border border-white/5 rounded-2xl p-6 shadow-lg h-full flex flex-col">
      <h3 className="text-[15px] font-medium text-accentTeal mb-6">Report Configuration</h3>

      <div className="space-y-6 flex-1">
        {/* Report Title */}
        <div>
          <label className="text-[11px] font-medium text-textSecondary mb-2 block">Report Title</label>
          <input 
            type="text" 
            defaultValue="Marine Survey Q4 2024" 
            className="w-full bg-[#040D1D] border border-white/10 rounded-lg py-2.5 px-4 text-sm text-textPrimary focus:outline-none focus:border-accentCyan/50 transition-colors"
          />
        </div>

        {/* Filters */}
        <div className="flex flex-col md:flex-row gap-4">
          <div className="flex-1 relative">
            <label className="text-[11px] font-medium text-textSecondary mb-2 block">Date Range</label>
            <div className="relative">
              <select className="w-full bg-[#040D1D] appearance-none border border-white/10 text-sm text-textPrimary py-2.5 pl-4 pr-10 rounded-lg cursor-pointer focus:outline-none focus:border-accentCyan/50 transition-colors">
                <option>Last 30 days</option>
                <option>Last Quarter</option>
                <option>Year to Date</option>
              </select>
              <ChevronDown size={14} className="absolute right-3 top-1/2 -translate-y-1/2 text-textSecondary pointer-events-none" />
            </div>
          </div>
          <div className="flex-1 relative">
            <label className="text-[11px] font-medium text-textSecondary mb-2 block">Report Type</label>
            <div className="relative">
              <select className="w-full bg-[#040D1D] appearance-none border border-white/10 text-sm text-textPrimary py-2.5 pl-4 pr-10 rounded-lg cursor-pointer focus:outline-none focus:border-accentCyan/50 transition-colors">
                <option>Comprehensive</option>
                <option>Summary</option>
                <option>Raw Data Report</option>
              </select>
              <ChevronDown size={14} className="absolute right-3 top-1/2 -translate-y-1/2 text-textSecondary pointer-events-none" />
            </div>
          </div>
        </div>

        {/* Checkboxes */}
        <div>
          <label className="text-[11px] font-medium text-textSecondary mb-3 block">Include Sections:</label>
          <div className="flex flex-col md:flex-row gap-4 md:gap-x-12">
             <div className="flex flex-col gap-3 flex-1">
                {checkboxItemsLeft.map((item, idx) => (
                  <label key={idx} className="flex items-center gap-3 cursor-pointer group">
                    <div className="relative flex items-center justify-center w-4 h-4">
                      <input 
                        type="checkbox" 
                        defaultChecked={item.checked}
                        className="peer appearance-none w-full h-full border border-white/20 rounded bg-[#040D1D] checked:bg-accentCyan checked:border-accentCyan transition-colors cursor-pointer"
                      />
                      <svg className="absolute w-2.5 h-2.5 text-[#060D1A] opacity-0 peer-checked:opacity-100 pointer-events-none" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round">
                        <polyline points="20 6 9 17 4 12"></polyline>
                      </svg>
                    </div>
                    <span className="text-[13px] text-textPrimary">{item.label}</span>
                  </label>
                ))}
             </div>
             
             <div className="flex flex-col gap-3 flex-1">
                {checkboxItemsRight.map((item, idx) => (
                  <label key={idx} className="flex items-center gap-3 cursor-pointer group">
                    <div className="relative flex items-center justify-center w-4 h-4">
                      <input 
                        type="checkbox" 
                        defaultChecked={item.checked}
                        className="peer appearance-none w-full h-full border border-white/20 rounded bg-[#040D1D] checked:bg-accentCyan checked:border-accentCyan transition-colors cursor-pointer"
                      />
                      <svg className="absolute w-2.5 h-2.5 text-[#060D1A] opacity-0 peer-checked:opacity-100 pointer-events-none" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round">
                        <polyline points="20 6 9 17 4 12"></polyline>
                      </svg>
                    </div>
                    <span className="text-[13px] text-textPrimary">{item.label}</span>
                  </label>
                ))}
             </div>
          </div>
        </div>
      </div>

      <button className="w-full mt-8 flex items-center justify-center gap-2 px-4 py-3 bg-accentCyan/10 border border-accentCyan/40 text-accentCyan rounded-lg text-sm font-semibold hover:bg-accentCyan/20 hover:border-accentCyan/60 transition-all shadow-[0_0_15px_rgba(0,229,255,0.05)]">
        <FileText size={16} />
        Generate Report
      </button>

    </div>
  );
}
