import React, { useState, useEffect } from 'react';
import Navbar from '../../components/Navbar';
import FilterControls from './components/FilterControls';
import ComparisonLineChart from './components/ComparisonLineChart';
import AnalysisStats from './components/AnalysisStats';
import { API_BASE_URL } from '../../config/api';

const API_BASE = `${API_BASE_URL}/api/marine`;

export default function CrossModuleLayout({ onNavigate }) {
  const [regions, setRegions] = useState([]);
  const [selectedRegion, setSelectedRegion] = useState('');
  const [timeRange, setTimeRange] = useState('10'); // days
  
  const [parameterX, setParameterX] = useState('temperature');
  const [parameterY, setParameterY] = useState('salinity');

  const [chartData, setChartData] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Initialize Regions
  useEffect(() => {
    async function fetchRegions() {
      try {
        const res = await fetch(`${API_BASE}/regions`);
        if (!res.ok) throw new Error('Failed to load regions');
        const data = await res.json();
        setRegions(data);
        const defaultRegion = data.find(r => r.region_name === 'Indian Ocean') || data.find(r => r.has_observations) || data[0];
        if (defaultRegion) setSelectedRegion(defaultRegion.region_name);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }
    fetchRegions();
  }, []);

  // Fetch Comparison Data
  useEffect(() => {
    if (!selectedRegion) return;
    
    let isMounted = true;
    
    async function fetchComparisonData(isBackground = false) {
      try {
        if (!isBackground) setLoading(true);
        if (!isBackground) setError(null);
        
        let targetRegion = regions.find(r => r.region_name === selectedRegion);
        if (!targetRegion) return;

        if (targetRegion.has_observations === false) {
           if (isMounted) setChartData([]);
           if (!isBackground && isMounted) setLoading(false);
           return;
        }

        // Calculate time bounds natively based on dropdown offsets
        const end = new Date();
        const start = new Date();
        start.setDate(end.getDate() - parseInt(timeRange));

        const url = `${API_BASE}/comparison?region=${encodeURIComponent(selectedRegion)}&parameter_x=${parameterX}&parameter_y=${parameterY}&start=${start.toISOString()}&end=${end.toISOString()}`;
        
        const res = await fetch(url);
        if (!res.ok) throw new Error('Failed to fetch analytical payload');

        const data = await res.json();
        
        if (isMounted) {
            // Ensure data is sorted
            const sorted = data.sort((a,b) => new Date(a.timestamp) - new Date(b.timestamp));
            setChartData(sorted);
        }
      } catch(err) {
        if (!isBackground && isMounted) setError(err.message);
      } finally {
        if (!isBackground && isMounted) setLoading(false);
      }
    }
    
    fetchComparisonData(false);
    
    const intervalId = setInterval(() => {
      fetchComparisonData(true);
    }, 15 * 60 * 1000);
    
    return () => {
      isMounted = false;
      clearInterval(intervalId);
    };
  }, [selectedRegion, regions, timeRange, parameterX, parameterY]);

  const targetRegionConfig = regions.find(r => r.region_name === selectedRegion);
  const hasObservations = targetRegionConfig?.has_observations ?? false;

  return (
    <div className="bg-[#040D1D] min-h-screen text-textPrimary flex flex-col relative font-sans">
      <Navbar activePage="Cross-Module Analysis" onNavigate={onNavigate} />

      <main className="flex-1 px-4 md:px-6 lg:px-8 py-8 w-full max-w-[1600px] mx-auto z-10 flex flex-col">
        
        {/* Header Section with Dropdown */}
        <div className="mb-6 flex flex-col md:flex-row justify-between md:items-end gap-4">
          <div>
            <h2 className="text-[28px] font-semibold text-accentCyan mb-1 tracking-wide">
              Cross-Module Analysis
            </h2>
            <p className="text-textSecondary text-sm">
              Integrated environmental and biological correlations
            </p>
          </div>
          
          <div className="flex flex-col md:items-end">
            <label htmlFor="region-select" className="text-xs text-textSecondary font-medium tracking-wider mb-1">
              OCEAN / REGION
            </label>
            <div className="relative inline-block w-full md:w-64 z-[600]">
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

        {/* Filter Controls Row */}
        <div className="mb-6 z-[500] relative">
          <FilterControls 
            timeRange={timeRange} setTimeRange={setTimeRange}
            parameterX={parameterX} setParameterX={setParameterX}
            parameterY={parameterY} setParameterY={setParameterY}
            hasObservations={hasObservations}
          />
        </div>

        {/* Main Content Areas */}
        <div className="flex flex-col gap-6 animate-in fade-in duration-500 z-10 w-full relative">
            <AnalysisStats 
              data={chartData} 
              parameterX={parameterX}
              parameterY={parameterY}
              loading={loading}
              hasObservations={hasObservations}
            />

            <ComparisonLineChart 
               data={chartData} 
               parameterX={parameterX}
               parameterY={parameterY}
               loading={loading}
               error={error}
               hasObservations={hasObservations}
               selectedRegion={selectedRegion}
            />
        </div>

      </main>
    </div>
  );
}
