import React, { useState, useEffect } from 'react';
import Navbar from '../../components/Navbar';
import StatCards from './components/StatCards';
import ChartPanel from './components/ChartPanel';
import { API_BASE_URL } from '../../config/api';

const API_BASE = `${API_BASE_URL}/api/marine`;

export default function DashboardLayout({ onNavigate }) {
  const [regions, setRegions] = useState([]);
  const [selectedRegion, setSelectedRegion] = useState('');
  
  const [latestData, setLatestData] = useState(null);
  const [chart1Data, setChart1Data] = useState([]);
  const [chart2Data, setChart2Data] = useState([]);
  
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Fetch Available Regions on Mount
  useEffect(() => {
    async function fetchRegions() {
      try {
        const res = await fetch(`${API_BASE}/regions`);
        if (!res.ok) throw new Error('Failed to load regions');
        const data = await res.json();
        setRegions(data);
        
        // Default to Arabian Sea if available
        const defaultRegion = data.find(r => r.region_name === 'Arabian Sea') || data[0];
        if (defaultRegion) {
          setSelectedRegion(defaultRegion.region_name);
        }
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }
    fetchRegions();
  }, []);

  // Fetch Region-Specific Data
  useEffect(() => {
    if (!selectedRegion) return;
    
    let isMounted = true;
    
    async function fetchRegionData(isBackground = false) {
      try {
        if (!isBackground) setLoading(true);
        if (!isBackground) setError(null);
        
        let targetRegion = regions.find(r => r.region_name === selectedRegion);
        if (!targetRegion) return;

        if (targetRegion.has_observations === false) {
           if (isMounted) {
               setLatestData(null);
               setChart1Data([]);
               setChart2Data([]);
           }
           if (!isBackground && isMounted) setLoading(false);
           return;
        }

        const [latestRes, chart1Res, chart2Res] = await Promise.all([
          fetch(`${API_BASE}/latest?region=${encodeURIComponent(selectedRegion)}`),
          fetch(`${API_BASE}/comparison?region=${encodeURIComponent(selectedRegion)}&parameter_x=salinity&parameter_y=temperature`),
          fetch(`${API_BASE}/comparison?region=${encodeURIComponent(selectedRegion)}&parameter_x=dissolved_oxygen&parameter_y=chlorophyll`)
        ]);

        if (!latestRes.ok || !chart1Res.ok || !chart2Res.ok) {
           throw new Error('Failed to fetch regional data');
        }

        if (isMounted) {
            setLatestData(await latestRes.json());
            setChart1Data(await chart1Res.json());
            setChart2Data(await chart2Res.json());
        }
      } catch(err) {
        if (!isBackground && isMounted) setError(err.message);
      } finally {
        if (!isBackground && isMounted) setLoading(false);
      }
    }
    
    fetchRegionData(false);
    
    const intervalId = setInterval(() => {
      fetchRegionData(true);
    }, 15 * 60 * 1000);
    
    return () => {
      isMounted = false;
      clearInterval(intervalId);
    };
  }, [selectedRegion, regions]);

  // Derived Properties
  const targetRegionConfig = regions.find(r => r.region_name === selectedRegion);
  const emptyState = !loading && (!targetRegionConfig || targetRegionConfig.has_observations === false);

  return (
    <div className="bg-[#040D1D] min-h-screen text-textPrimary flex flex-col relative overflow-hidden font-sans">
      {/* Background ambient light effects */}
      <div className="absolute top-0 left-1/4 w-[500px] h-[500px] bg-accentCyan/5 rounded-full blur-[120px] pointer-events-none"></div>
      <div className="absolute bottom-1/4 right-0 w-[600px] h-[600px] bg-teal-500/5 rounded-full blur-[150px] pointer-events-none"></div>

      <Navbar activePage="Dashboard" onNavigate={onNavigate} />

      <main className="flex-1 px-4 md:px-6 lg:px-8 py-8 w-full max-w-[1600px] mx-auto z-10">
        
        {/* Header Section with Dropdown */}
        <div className="mb-8 flex flex-col md:flex-row md:items-end md:justify-between gap-4">
          <div>
            <h2 className="text-3xl font-light text-accentCyan mb-2 font-semibold tracking-wide shadow-accentCyan/20 drop-shadow-md">
              Dashboard
            </h2>
            <p className="text-textSecondary text-sm md:text-base">
              Real-time marine data analytics localized
            </p>
          </div>
          
          <div className="flex flex-col items-start md:items-end">
            <label htmlFor="region-select" className="text-xs text-textSecondary mb-1 font-medium tracking-wide">
              OCEAN / REGION
            </label>
            <div className="relative">
              <select 
                id="region-select" 
                value={selectedRegion}
                onChange={(e) => setSelectedRegion(e.target.value)}
                className="appearance-none bg-panel/50 border border-white/10 text-white pl-4 pr-10 py-2.5 rounded-lg shadow-sm focus:outline-none focus:border-accentCyan/50 focus:ring-1 focus:ring-accentCyan/50 transition-all font-medium backdrop-blur-md min-w-[220px] cursor-pointer"
              >
                {regions.map(r => (
                  <option key={r.region_id} value={r.region_name} className="bg-[#0A1628] text-white">
                    {r.region_name}
                  </option>
                ))}
              </select>
              <div className="pointer-events-none absolute inset-y-0 right-0 flex items-center px-3 text-textSecondary">
                <svg className="fill-current h-4 w-4" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20"><path d="M5.293 7.293a1 1 0 011.414 0L10 10.586l3.293-3.293a1 1 0 111.414 1.414l-4 4a1 1 0 01-1.414 0l-4-4a1 1 0 010-1.414z"/></svg>
              </div>
            </div>
          </div>
        </div>

        {emptyState ? (
          <div className="h-[400px] flex items-center justify-center text-textSecondary bg-panel/30 border border-white/5 rounded-2xl animate-in fade-in duration-500">
             <span className="text-lg">No marine data available for this region.</span>
          </div>
        ) : (
          <div className="animate-in fade-in slide-in-from-bottom-4 duration-500 ease-out">
            {/* Stats Cards Row */}
            <div className="mb-10">
              <StatCards 
                 latestData={latestData} 
                 stationCount={targetRegionConfig?.station_count} 
                 selectedRegion={selectedRegion} 
                 loading={loading} 
                 error={error} 
              />
            </div>

            {/* Chart Section */}
            <div>
              <ChartPanel 
                 chart1Data={chart1Data} 
                 chart2Data={chart2Data} 
                 loading={loading} 
                 error={error} 
              />
            </div>
          </div>
        )}

      </main>
    </div>
  );
}
