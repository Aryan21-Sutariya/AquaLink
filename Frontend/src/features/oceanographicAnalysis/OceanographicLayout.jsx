import React, { useState } from 'react';
import Navbar from '../../components/Navbar';
import StatCards from './components/StatCards';
import MapPanel from './components/MapPanel';
import FiltersPanel from './components/FiltersPanel';

export default function OceanographicLayout({ onNavigate }) {
  const [activeTab, setActiveTab] = useState('Map');

  return (
    <div className="bg-[#040D1D] min-h-screen text-textPrimary flex flex-col relative font-sans">
      <Navbar activePage="Oceanographic" onNavigate={onNavigate} />

      <main className="flex-1 px-4 md:px-6 lg:px-8 py-8 w-full max-w-[1600px] mx-auto z-10">
        
        {/* Header Section */}
        <div className="mb-8">
          <h2 className="text-[28px] font-semibold text-accentCyan mb-1 tracking-wide">
            Oceanographic Analysis
          </h2>
          <p className="text-textSecondary text-sm">
            Real-time marine environmental monitoring
          </p>
        </div>

        {/* Stats Cards Row */}
        <div className="mb-8">
          <StatCards />
        </div>

        {/* Tabs */}
        <div className="flex items-center gap-6 border-b border-white/10 mb-6">
          {['Map', 'Stations'].map(tab => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`pb-3 text-sm font-medium transition-all relative ${
                activeTab === tab ? 'text-accentCyan' : 'text-textSecondary hover:text-textPrimary'
              }`}
            >
              {tab}
              {activeTab === tab && (
                <div className="absolute bottom-[-1px] left-0 w-full h-[2px] bg-accentCyan" />
              )}
            </button>
          ))}
        </div>

        {/* Content Section */}
        {activeTab === 'Map' && (
          <div className="grid grid-cols-1 xl:grid-cols-4 gap-6 animate-in fade-in duration-500">
            {/* Map Area */}
            <div className="xl:col-span-3">
              <MapPanel />
            </div>
            
            {/* Sidebar Controls */}
            <div className="xl:col-span-1 space-y-6">
              <FiltersPanel />
            </div>
          </div>
        )}

        {activeTab === 'Stations' && (
           <div className="h-64 flex items-center justify-center bg-panel/30 border border-white/5 rounded-2xl animate-in fade-in zoom-in duration-500">
             <span className="text-textSecondary flex items-center gap-2">Stations List coming soon...</span>
           </div>
        )}
      </main>
    </div>
  );
}
