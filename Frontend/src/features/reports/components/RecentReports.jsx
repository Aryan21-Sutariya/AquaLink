import React from 'react';

export default function RecentReports({ reports, onSelectReport }) {
  return (
    <div className="bg-[#0A1224] border border-white/5 rounded-2xl p-6 shadow-lg h-full flex flex-col">
      <h3 className="text-[15px] font-medium text-accentTeal mb-5 uppercase tracking-wider">Recent Generations (Session)</h3>
      
      <div className="flex-1 overflow-y-auto no-scrollbar flex flex-col gap-3 min-h-[150px]">
        {reports.length === 0 ? (
           <div className="flex-1 flex flex-col items-center justify-center text-textSecondary">
               <span className="text-sm">No active reports generated.</span>
               <span className="text-xs mt-1 text-center">Execute generation panel to instantiate structures.</span>
           </div>
        ) : (
           reports.map((report, idx) => (
             <div 
                key={idx} 
                onClick={() => onSelectReport(report)}
                className="flex flex-col p-3.5 bg-[#030914]/80 border border-white/5 rounded-xl hover:bg-white/10 hover:border-white/20 transition-all cursor-pointer group"
             >
               <span className="text-[13px] font-medium text-textPrimary mb-1 group-hover:text-accentCyan transition-colors line-clamp-2">
                 {report.title}
               </span>
               <span className="text-[11px] text-textSecondary">
                 {new Date(report.timestamp).toLocaleTimeString()} • Generated Native
               </span>
             </div>
           ))
        )}
      </div>
      
      <div className="mt-4 pt-4 border-t border-white/5 flex justify-center text-center">
         <span className="text-[10px] text-textSecondary italic leading-tight">Reports are stored strictly in secure ephemeral browser state. Navigating away will clear active structures.</span>
      </div>
    </div>
  );
}
