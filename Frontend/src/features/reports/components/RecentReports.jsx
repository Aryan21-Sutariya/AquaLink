import React from 'react';

const reports = [
  { title: 'Q4 Marine Survey', date: 'Nov 22, 2024', size: '2.4 MB' },
  { title: 'Species Analysis Oct', date: 'Oct 15, 2024', size: '1.8 MB' },
  { title: 'Environmental Trends', date: 'Sep 30, 2024', size: '3.2 MB' }
];

export default function RecentReports() {
  return (
    <div className="bg-[#0A1224] border border-white/5 rounded-2xl p-6 shadow-lg flex-1">
      <h3 className="text-[15px] font-medium text-accentTeal mb-5">Recent Reports</h3>
      
      <div className="flex flex-col gap-3">
        {reports.map((report, idx) => (
          <div key={idx} className="flex flex-col p-3.5 bg-[#060D1A]/50 border border-white/5 rounded-xl hover:bg-white/5 transition-colors cursor-pointer group">
            <span className="text-[13px] font-medium text-textPrimary mb-1 group-hover:text-accentCyan transition-colors">{report.title}</span>
            <span className="text-[11px] text-textSecondary">{report.date} • {report.size}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
