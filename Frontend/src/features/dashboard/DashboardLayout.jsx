import React, { useState } from 'react';
import Navbar from '../../components/Navbar';
import StatCards from './components/StatCards';
import ChartPanel from './components/ChartPanel';

export default function DashboardLayout({ onNavigate }) {
  const [activeTab, setActiveTab] = useState('Oceanographic Data');
  const tabs = ['Oceanographic Data', 'Biodiversity', 'Trends'];

  return (
    <div className="bg-[#040D1D] min-h-screen text-textPrimary flex flex-col relative overflow-hidden font-sans">
      {/* Background ambient light effects */}
      <div className="absolute top-0 left-1/4 w-[500px] h-[500px] bg-accentCyan/5 rounded-full blur-[120px] pointer-events-none"></div>
      <div className="absolute bottom-1/4 right-0 w-[600px] h-[600px] bg-teal-500/5 rounded-full blur-[150px] pointer-events-none"></div>

      <Navbar activePage="Dashboard" onNavigate={onNavigate} />

      <main className="flex-1 px-4 md:px-6 lg:px-8 py-8 w-full max-w-[1600px] mx-auto z-10">
        
        {/* Header Section */}
        <div className="mb-8">
          <h2 className="text-3xl font-light text-accentCyan mb-2 font-semibold tracking-wide shadow-accentCyan/20 drop-shadow-md">
            Dashboard
          </h2>
          <p className="text-textSecondary text-sm md:text-base">
            Real-time marine data analytics overview
          </p>
        </div>

        {/* Stats Cards Row */}
        <div className="mb-10">
          <StatCards />
        </div>

        {/* Tabs */}
        <div className="flex items-center gap-8 border-b border-white/10 mb-8 overflow-x-auto no-scrollbar">
          {tabs.map(tab => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`pb-3 text-sm md:text-base font-medium transition-all relative whitespace-nowrap ${
                activeTab === tab ? 'text-accentCyan' : 'text-textSecondary hover:text-white'
              }`}
            >
              {tab}
              {activeTab === tab && (
                <div className="absolute bottom-0 left-0 w-full h-[3px] rounded-t-lg bg-accentCyan shadow-[0_0_12px_rgba(0,229,255,0.8)] transition-all duration-300" />
              )}
            </button>
          ))}
        </div>

        {/* Chart Section */}
        {activeTab === 'Oceanographic Data' && (
          <div className="animate-in fade-in slide-in-from-bottom-4 duration-500 ease-out">
            <ChartPanel />
          </div>
        )}
        
        {activeTab === 'Biodiversity' && (
           <div className="h-64 flex items-center justify-center glass-panel rounded-2xl animate-in fade-in zoom-in duration-500">
             <span className="text-textSecondary flex items-center gap-2"><div className="w-2 h-2 rounded-full bg-accentTeal animate-pulse"></div> Biodiversity Module loading data...</span>
           </div>
        )}

        {activeTab === 'Trends' && (
           <div className="h-64 flex items-center justify-center glass-panel rounded-2xl animate-in fade-in zoom-in duration-500">
             <span className="text-textSecondary flex items-center gap-2"><div className="w-2 h-2 rounded-full bg-indigo-400 animate-pulse"></div> Analytics Engine computing trends...</span>
           </div>
        )}

      </main>
    </div>
  );
}
