import React, { useState } from 'react';
import Navbar from '../../components/Navbar';
import FilterControls from './components/FilterControls';
import CorrelationMatrix from './components/CorrelationMatrix';
import AbundanceScatterChart from './components/AbundanceScatterChart';
import AnalysisStats from './components/AnalysisStats';

export default function CrossModuleLayout({ onNavigate }) {
  const [activeTab, setActiveTab] = useState('Correlations');
  const tabs = ['Correlations', 'Temporal Trends', 'Spatial Patterns', 'Multivariate Analysis'];

  return (
    <div className="bg-[#040D1D] min-h-screen text-textPrimary flex flex-col relative font-sans">
      <Navbar activePage="Cross-Module Analysis" onNavigate={onNavigate} />

      <main className="flex-1 px-4 md:px-6 lg:px-8 py-8 w-full max-w-[1600px] mx-auto z-10 flex flex-col">
        
        {/* Header Section */}
        <div className="mb-6">
          <h2 className="text-[28px] font-semibold text-accentCyan mb-1 tracking-wide">
            Cross-Module Analysis
          </h2>
          <p className="text-textSecondary text-sm">
            Integrated environmental and biological correlations
          </p>
        </div>

        {/* Filter Controls Row */}
        <div className="mb-8">
          <FilterControls />
        </div>

        {/* Tabs */}
        <div className="flex items-center gap-6 border-b border-white/10 mb-6 overflow-x-auto no-scrollbar">
          {tabs.map(tab => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`pb-3 text-sm font-medium transition-all relative whitespace-nowrap ${
                activeTab === tab ? 'text-accentCyan' : 'text-textSecondary hover:text-textPrimary'
              }`}
            >
              {tab}
              {activeTab === tab && (
                <div className="absolute bottom-[-1px] left-0 w-full h-[2px] bg-accentCyan shadow-[0_0_8px_rgba(0,229,255,0.8)]" />
              )}
            </button>
          ))}
        </div>

        {/* Main Content Areas */}
        {activeTab === 'Correlations' && (
          <div className="flex flex-col gap-6 animate-in fade-in duration-500">
            {/* Top row: Left Matrix & Right Scatter Plot */}
            <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
              <CorrelationMatrix />
              <AbundanceScatterChart />
            </div>

            {/* Bottom Row Stats */}
            <AnalysisStats />
          </div>
        )}

        {activeTab !== 'Correlations' && (
           <div className="h-64 flex items-center justify-center bg-panel/30 border border-white/5 rounded-2xl animate-in fade-in zoom-in duration-500">
             <span className="text-textSecondary space-x-2 flex items-center gap-2">
                 <div className="w-2 h-2 rounded-full bg-accentTeal animate-ping"></div> 
                 {activeTab} engine processing...
            </span>
           </div>
        )}

      </main>
    </div>
  );
}
