import React from 'react';
import Navbar from '../../components/Navbar';
import StatCards from './components/StatCards';
import Sidebar from './components/Sidebar';
import MapArea from './components/MapArea';

export default function SpatialMappingLayout({ onNavigate }) {
  return (
    <div className="bg-[#040D1D] min-h-screen text-textPrimary flex flex-col relative font-sans">
      <Navbar activePage="Spatial Mapping & GIS" onNavigate={onNavigate} />

      <main className="flex-1 px-4 md:px-6 lg:px-8 py-8 w-full max-w-[1600px] mx-auto z-10 flex flex-col">
        
        {/* Header Section */}
        <div className="mb-6">
          <h2 className="text-[28px] font-semibold text-accentCyan mb-1 tracking-wide">
            Spatial Mapping & GIS Analysis
          </h2>
          <p className="text-textSecondary text-sm">
            Advanced geospatial analysis and mapping tools
          </p>
        </div>

        {/* Stats Cards Row */}
        <div className="mb-6">
          <StatCards />
        </div>

        {/* Main Content Split */}
        <div className="flex flex-col lg:flex-row gap-6 flex-1 min-h-[600px]">
          {/* Left Sidebar */}
          <div className="w-full lg:w-[320px] xl:w-[360px] flex-shrink-0 animate-in fade-in duration-500">
            <Sidebar />
          </div>

          {/* Right Map Area */}
          <div className="flex-1 animate-in fade-in duration-500 delay-100">
            <MapArea />
          </div>
        </div>

      </main>
    </div>
  );
}
