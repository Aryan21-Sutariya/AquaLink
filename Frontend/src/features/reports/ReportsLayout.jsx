import React, { useState, useEffect } from 'react';
import Navbar from '../../components/Navbar';
import ReportConfiguration from './components/ReportConfiguration';
import StatCards from './components/StatCards';
import ExportFormats from './components/ExportFormats';
import RecentReports from './components/RecentReports';
import { Sparkles, AlertTriangle, Info, TrendingUp, TrendingDown, Minus } from 'lucide-react';
import { API_BASE_URL, authFetch } from '../../config/api';

const API_BASE = `${API_BASE_URL}/api`;

export default function ReportsLayout({ onNavigate }) {
  const [regions, setRegions] = useState([]);
  
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState(null);
  const [activeReport, setActiveReport] = useState(null);
  
  const [sessionReports, setSessionReports] = useState([]);

  useEffect(() => {
    async function fetchRegions() {
      try {
        const res = await fetch(`${API_BASE}/marine/regions`);
        if (res.ok) {
          const data = await res.json();
          setRegions(data);
        }
      } catch (err) {
        console.error("Failed to load regions:", err);
      }
    }
    fetchRegions();
  }, []);

  const handleGenerate = async (config) => {
    try {
      setGenerating(true);
      setError(null);
      
      const payload = {
         region: config.region,
         timeframe_label: config.timeframeLabel,
         start_date: config.startDate,
         end_date: config.endDate,
         parameters: config.parameters
      };

      const res = await authFetch(`${API_BASE}/reports/generate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      
      if (!res.ok) {
         const d = await res.json();
         throw new Error(d.detail || 'Failed to generate report');
      }

      const generatedData = await res.json();
      
      const ts = new Date().toLocaleTimeString();
      const reportTitle = `${config.region} - ${config.reportType} (${ts})`;
      const historyItem = { title: reportTitle, data: generatedData, timestamp: new Date() };
      
      setSessionReports(prev => [historyItem, ...prev]);
      setActiveReport(generatedData);

    } catch (err) {
      setError(err.message);
    } finally {
      setGenerating(false);
    }
  };

  const renderTrendIcon = (t) => {
      if (t === 'Increasing') return <TrendingUp size={14} className="text-emerald-400" />;
      if (t === 'Decreasing') return <TrendingDown size={14} className="text-rose-400" />;
      return <Minus size={14} className="text-textSecondary" />;
  };

  return (
    <div className="bg-[#040D1D] min-h-screen text-textPrimary flex flex-col relative font-sans overflow-x-hidden">
      <Navbar activePage="Reports" onNavigate={onNavigate} />

      <main className="flex-1 px-4 md:px-6 lg:px-8 py-8 w-full max-w-[1600px] mx-auto z-10 flex flex-col gap-6">
        
        {/* Header Section */}
        <div>
          <h2 className="text-[28px] font-semibold text-accentCyan mb-1 tracking-wide flex items-center gap-3">
            Reports & Analytics
            {generating && <Sparkles className="text-[#c084fc] animate-pulse" size={24} />}
          </h2>
          <p className="text-textSecondary text-sm">
            Generate professional marine intelligence reports from analyzed structured data natively
          </p>
        </div>

        {error && (
           <div className="bg-red-900/20 border border-red-500/30 text-red-400 p-4 rounded-xl flex items-center gap-3 w-full">
              <AlertTriangle className="text-red-500" size={18} />
              <span className="text-sm font-medium">Generation Error: {error}</span>
           </div>
        )}

        {/* 1. Report Configuration Pipeline */}
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6 relative z-[500]">
           <div className="lg:col-span-4">
               <ReportConfiguration 
                 regions={regions} 
                 onGenerate={handleGenerate} 
                 generating={generating} 
               />
           </div>
        </div>

        {activeReport && !generating && (
           <div className="flex flex-col gap-6 w-full animate-in fade-in duration-700" id="report-preview-container">
               
               {/* 2. Report Overview KPI Cards */}
               <StatCards metadata={activeReport.report_metadata} statistics={activeReport.statistics} />

               {/* 4. Parameter Statistics + 8. Data Quality */}
               <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                   <div className="lg:col-span-2 bg-[#0A1224] border border-white/5 rounded-2xl p-6 shadow-lg">
                       <h3 className="text-[13px] font-semibold text-accentTeal mb-5 tracking-wider uppercase">Parameter Statistics</h3>
                       <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                          {Object.entries(activeReport.statistics).map(([param, stats]) => (
                             <div key={param} className="p-4 bg-[#030914]/80 border border-white/5 rounded-xl">
                                <div className="text-[12px] text-textSecondary uppercase tracking-widest font-semibold mb-3 border-b border-white/5 pb-2 capitalize">{param.replace('_', ' ')}</div>
                                <div className="grid grid-cols-2 gap-y-3 gap-x-2">
                                   <div><span className="text-[10px] text-textSecondary block uppercase">Minimum</span><span className="text-accentCyan font-medium font-mono text-sm">{stats.min}</span></div>
                                   <div><span className="text-[10px] text-textSecondary block uppercase">Maximum</span><span className="text-emerald-400 font-medium font-mono text-sm">{stats.max}</span></div>
                                   <div><span className="text-[10px] text-textSecondary block uppercase">Average</span><span className="text-white font-medium font-mono text-sm">{stats.average}</span></div>
                                   <div>
                                       <span className="text-[10px] text-textSecondary block uppercase">Trend</span>
                                       <div className="flex items-center gap-1.5"><span className="text-white font-medium text-xs">{stats.trend_direction}</span>{renderTrendIcon(stats.trend_direction)}</div>
                                   </div>
                                </div>
                             </div>
                          ))}
                       </div>
                   </div>

                   <div className="lg:col-span-1 bg-[#0A1224] border border-white/5 rounded-2xl p-6 shadow-lg flex flex-col gap-5">
                       <h3 className="text-[13px] font-semibold text-blue-400 tracking-wider uppercase">Data Quality</h3>
                       <div className="p-5 bg-blue-900/10 border border-blue-500/20 rounded-xl space-y-4">
                          <div className="flex justify-between items-center border-b border-blue-500/10 pb-3">
                              <span className="text-xs text-textSecondary uppercase tracking-wider">Valid Observations</span>
                              <span className="text-blue-400 font-mono font-medium">{activeReport.report_metadata.observation_count}</span>
                          </div>
                          <div className="flex justify-between items-center border-b border-blue-500/10 pb-3">
                              <span className="text-xs text-textSecondary uppercase tracking-wider">Expected Obs.</span>
                              <span className="text-textSecondary font-mono font-medium">{activeReport.report_metadata.expected_observation_count}</span>
                          </div>
                          <div className="flex justify-between items-center pt-1">
                              <span className="text-xs text-textSecondary uppercase tracking-wider">Completeness</span>
                              <span className={`font-mono font-semibold ${activeReport.report_metadata.completeness_percentage >= 90 ? 'text-emerald-400' : 'text-amber-400'}`}>
                                  {activeReport.report_metadata.completeness_percentage}%
                              </span>
                          </div>
                       </div>
                       <p className="text-[11px] text-textSecondary/70 italic leading-relaxed mt-auto">
                          Data completeness evaluates strictly against expected continuous chronological intervals over the selected `{activeReport.report_metadata.timeframe}` bounds.
                       </p>
                   </div>
               </div>

               {/* 5. Correlation Analysis + 6. Notable Conditions */}
               <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                   <div className="bg-[#0A1224] border border-white/5 rounded-2xl p-6 shadow-lg">
                       <h3 className="text-[13px] font-semibold text-[#c084fc] mb-5 tracking-wider uppercase">Correlation Analysis</h3>
                       <div className="space-y-3 max-h-[300px] overflow-y-auto no-scrollbar">
                          {activeReport.correlations && activeReport.correlations.map((corr, idx) => (
                             <div key={idx} className="flex justify-between items-center p-3.5 bg-[#030914]/80 border border-white/5 rounded-xl">
                                <div>
                                    <span className="text-xs font-semibold text-white/90 capitalize block mb-1">
                                        {corr.parameter_x.replace('_',' ')} ↔ {corr.parameter_y.replace('_',' ')}
                                    </span>
                                    <span className={`text-[10px] uppercase font-bold tracking-wider ${corr.relationship.includes('Strong') ? 'text-[#c084fc]' : 'text-textSecondary'}`}>
                                        {corr.relationship}
                                    </span>
                                </div>
                                <div className="text-right">
                                    <span className="text-[10px] text-textSecondary uppercase block mb-1">Pearson r</span>
                                    <span className="text-[#c084fc] font-mono font-medium">{corr.r_value}</span>
                                </div>
                             </div>
                          ))}
                          {!activeReport.correlations?.length && <p className="text-xs text-textSecondary">Not enough parameters selected for correlation analysis.</p>}
                       </div>
                   </div>

                   <div className="bg-[#0A1224] border border-white/5 rounded-2xl p-6 shadow-lg">
                       <h3 className="text-[13px] font-semibold text-rose-400 mb-5 tracking-wider uppercase">Notable Conditions</h3>
                       <div className="space-y-3 max-h-[300px] overflow-y-auto no-scrollbar">
                          {activeReport.notable_conditions && activeReport.notable_conditions.map((nc, idx) => {
                             let tsStr = "Unknown";
                             try { tsStr = new Date(nc.timestamp).toLocaleString('en-US', { month: 'short', day: 'numeric', hour: '2-digit', timeZoneName: 'short' }); } catch(e){}
                             return (
                               <div key={idx} className="flex justify-between items-center p-3.5 bg-[#030914]/80 border border-white/5 rounded-xl">
                                  <div>
                                      <span className="text-xs font-medium text-white/90 block mb-1">{nc.metric}</span>
                                      <span className="text-[10px] text-textSecondary block">{tsStr}</span>
                                  </div>
                                  <div className="text-right">
                                      <span className="text-rose-400 font-mono font-medium text-sm">{nc.value}</span>
                                  </div>
                               </div>
                             );
                          })}
                          {!activeReport.notable_conditions?.length && <p className="text-xs text-textSecondary">No notable conditions detected.</p>}
                       </div>
                   </div>
               </div>

               {/* 7. AI Marine Intelligence */}
               <div className="bg-[#030914] border border-accentCyan/20 shadow-[0_0_30px_rgba(0,229,255,0.05)] rounded-2xl p-6 flex flex-col relative overflow-hidden">
                   <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-accentCyan to-[#c084fc]"></div>
                   
                   <div className="flex items-center gap-3 mb-6 border-b border-white/5 pb-5">
                       <div className="p-2.5 bg-accentCyan/10 text-accentCyan rounded-xl border border-accentCyan/20">
                           <Sparkles size={22} className="animate-pulse" />
                       </div>
                       <div>
                           <h3 className="text-lg font-semibold text-accentCyan tracking-wide leading-tight">AI-GENERATED OBSERVATIONS & RECOMMENDATIONS</h3>
                           <p className="text-[11px] text-textSecondary uppercase tracking-widest mt-1 flex items-center gap-1">
                              <Info size={12} /> Interpretative Generative Node • Derived Strictly from DB Constraints
                           </p>
                       </div>
                   </div>

                   <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                       <div className="space-y-8">
                           <div>
                              <h4 className="text-xs text-textSecondary font-semibold uppercase tracking-[0.15em] mb-3">Executive Summary</h4>
                              <p className="text-sm text-white/80 leading-relaxed font-light">{activeReport.ai_report?.executive_summary}</p>
                           </div>

                           <div>
                              <h4 className="text-xs text-textSecondary font-semibold uppercase tracking-[0.15em] mb-3">Key Insights</h4>
                              <ul className="space-y-2.5">
                                 {activeReport.ai_report?.key_insights?.map((insight, idx) => (
                                   <li key={idx} className="text-sm text-white/80 flex items-start gap-3">
                                      <span className="text-accentCyan mt-1 text-[10px]">▶</span>
                                      <span className="font-light">{insight}</span>
                                   </li>
                                 ))}
                              </ul>
                           </div>
                           
                           <div>
                              <h4 className="text-xs text-textSecondary font-semibold uppercase tracking-[0.15em] mb-3">Data Quality Analysis</h4>
                              <p className="text-sm text-white/80 leading-relaxed font-light italic opacity-90 border-l-2 border-white/10 pl-4">{activeReport.ai_report?.data_quality_comment}</p>
                           </div>
                       </div>

                       <div className="space-y-8 p-6 bg-white/[0.02] rounded-xl border border-white/5">
                           
                           <div>
                              <h4 className="text-xs text-textSecondary font-semibold uppercase tracking-[0.15em] mb-3">Trend Interpretation</h4>
                              <ul className="space-y-2.5">
                                 {activeReport.ai_report?.trend_interpretation?.map((insight, idx) => (
                                   <li key={idx} className="text-sm text-white/80 flex items-start gap-3">
                                      <span className="text-emerald-400 mt-1 text-[10px]">❖</span>
                                      <span className="font-light">{insight}</span>
                                   </li>
                                 ))}
                              </ul>
                           </div>

                           <div>
                              <h4 className="text-xs text-textSecondary font-semibold uppercase tracking-[0.15em] mb-3">Correlation Interpretations</h4>
                              <ul className="space-y-2.5">
                                 {activeReport.ai_report?.correlation_interpretation?.map((insight, idx) => (
                                   <li key={idx} className="text-sm text-white/80 flex items-start gap-3">
                                      <span className="text-[#c084fc] mt-1 text-[10px]">☍</span>
                                      <span className="font-light">{insight}</span>
                                   </li>
                                 ))}
                              </ul>
                              <p className="text-[10px] text-textSecondary mt-4 bg-black/20 p-2 rounded-md">
                                 * Note: Correlations mapped structurally do not implicitly denote causational realities natively.
                              </p>
                           </div>

                           <div className="pt-4 border-t border-white/10">
                              <h4 className="text-xs text-textSecondary font-semibold uppercase tracking-[0.15em] mb-3 text-emerald-400">Scientific Recommendations</h4>
                              <ul className="list-none space-y-3">
                                 {activeReport.ai_report?.recommendations?.map((rec, idx) => (
                                   <li key={idx} className="text-sm text-emerald-400/90 flex gap-3">
                                      <span className="opacity-50">•</span>
                                      <span className="font-medium">{rec}</span>
                                   </li>
                                 ))}
                              </ul>
                           </div>
                       </div>
                   </div>
               </div>

               {/* 9. Export & Recent Generations Row */}
               <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                   <ExportFormats 
                      reportData={activeReport}
                      title={`${activeReport.report_metadata.region}_Marine_Analysis`} 
                   />
                   <RecentReports 
                      reports={sessionReports} 
                      onSelectReport={(r) => setActiveReport(r.data)} 
                   />
               </div>

           </div>
        )}

      </main>
    </div>
  );
}
