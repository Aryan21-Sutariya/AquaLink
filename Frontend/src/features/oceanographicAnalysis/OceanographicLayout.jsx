import React, { useState, useEffect } from 'react';
import Navbar from '../../components/Navbar';
import StatCards from './components/StatCards';
import MapPanel from './components/MapPanel';
import FiltersPanel from './components/FiltersPanel';
import { API_BASE_URL } from '../../config/api';

const API_BASE = `${API_BASE_URL}/api/marine`;

export default function OceanographicLayout({ onNavigate }) {
  const [regions, setRegions] = useState([]);
  const [selectedRegion, setSelectedRegion] = useState('');
  const [activeParam, setActiveParam] = useState('temperature');
  
  const [latestData, setLatestData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    async function fetchRegions() {
      try {
        const res = await fetch(`${API_BASE}/regions`);
        if (!res.ok) throw new Error('Failed to load regions');
        const data = await res.json();
        setRegions(data);
        const defaultRegion = data.find(r => r.region_name === 'Arabian Sea') || data[0];
        if (defaultRegion) setSelectedRegion(defaultRegion.region_name);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }
    fetchRegions();
  }, []);

  useEffect(() => {
    if (!selectedRegion) return;
    
    let isMounted = true;
    
    async function fetchLatestData(isBackground = false) {
      try {
        if (!isBackground) setLoading(true);
        if (!isBackground) setError(null);
        
        let targetRegion = regions.find(r => r.region_name === selectedRegion);
        if (!targetRegion) return;

        if (targetRegion.has_observations === false) {
           if (isMounted) setLatestData(null);
           if (!isBackground && isMounted) setLoading(false);
           return;
        }

        const res = await fetch(`${API_BASE}/latest?region=${encodeURIComponent(selectedRegion)}`);
        if (!res.ok) throw new Error('Failed to fetch selected region data');

        const data = await res.json();
        if (isMounted) setLatestData(data);
      } catch(err) {
        if (!isBackground && isMounted) setError(err.message);
      } finally {
        if (!isBackground && isMounted) setLoading(false);
      }
    }
    
    fetchLatestData(false);
    
    const intervalId = setInterval(() => {
      fetchLatestData(true);
    }, 15 * 60 * 1000); // 15 minutes
    
    return () => {
      isMounted = false;
      clearInterval(intervalId);
    };
  }, [selectedRegion, regions]);

  const targetRegionConfig = regions.find(r => r.region_name === selectedRegion);

  return (
    <div className="bg-[#040D1D] min-h-screen text-textPrimary flex flex-col relative font-sans">
      <Navbar activePage="Oceanographic" onNavigate={onNavigate} />

      <main className="flex-1 px-4 md:px-6 lg:px-8 py-8 w-full max-w-[1600px] mx-auto z-10">
        
        {/* Header Section with Dropdown */}
        <div className="mb-8 flex flex-col md:flex-row justify-between md:items-end gap-4">
          <div>
            <h2 className="text-[28px] font-semibold text-accentCyan mb-1 tracking-wide shadow-accentCyan/10 drop-shadow">
              Oceanographic Analysis
            </h2>
            <p className="text-textSecondary text-sm md:text-base">
              Real-time marine environmental monitoring
            </p>
          </div>

          <div className="flex flex-col md:items-end">
            <label htmlFor="region-select" className="text-xs text-textSecondary font-medium tracking-wider mb-1">
              OCEAN / REGION
            </label>
            <div className="relative inline-block w-full md:w-64">
              <select 
                id="region-select" 
                value={selectedRegion}
                onChange={(e) => setSelectedRegion(e.target.value)}
                className="w-full appearance-none bg-panel/50 border border-white/10 text-white px-4 py-2.5 rounded-lg shadow-sm focus:outline-none focus:border-accentCyan/50 focus:ring-1 focus:ring-accentCyan/50 transition-all font-medium backdrop-blur-md cursor-pointer"
              >
                {regions.map(r => (
                  <option key={r.region_id} value={r.region_name} className="bg-[#0A1628] text-white">
                    {r.region_name}
                  </option>
                ))}
              </select>
              <div className="pointer-events-none absolute inset-y-0 right-0 flex items-center px-3 text-white/50">
                <svg className="fill-current h-4 w-4" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20"><path d="M5.293 7.293a1 1 0 011.414 0L10 10.586l3.293-3.293a1 1 0 111.414 1.414l-4 4a1 1 0 01-1.414 0l-4-4a1 1 0 010-1.414z"/></svg>
              </div>
            </div>
          </div>
        </div>

        {/* Stats Cards Row */}
        <div className="mb-8">
          <StatCards 
            latestData={latestData} 
            stationCount={targetRegionConfig?.station_count} 
            selectedRegion={selectedRegion} 
            loading={loading}
          />
        </div>

        {/* Content Section */}
        <div className="grid grid-cols-1 xl:grid-cols-4 gap-6 animate-in fade-in duration-500">
          
          {/* Map Area */}
          <div className="xl:col-span-3">
             <MapPanel 
               latestData={latestData} 
               activeParam={activeParam} 
               loading={loading}
               selectedRegion={selectedRegion}
               hasObservations={targetRegionConfig?.has_observations}
             />
          </div>
          
          {/* Sidebar Controls */}
          <div className="xl:col-span-1 space-y-6">
             <FiltersPanel 
               activeParam={activeParam} 
               setActiveParam={setActiveParam}
               targetRegionConfig={targetRegionConfig}
               latestData={latestData}
             />
          </div>
        </div>

      </main>
    </div>
  );
}
