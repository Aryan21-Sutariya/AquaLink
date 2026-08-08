import React, { useEffect, useRef, useState } from 'react';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import { MAP_PROVIDERS, isSatelliteAvailable } from '../config/mapProviders';

// Scale dictionaries providing normalized aesthetic bounds
const PARAM_CONFIG = {
  temperature: { name: 'Temperature (°C)', unit: '°C' },
  salinity: { name: 'Salinity (PSU)', unit: ' PSU' },
  ph: { name: 'pH Level', unit: '' },
  dissolved_oxygen: { name: 'Dissolved Oxygen (mg/L)', unit: ' mg/L' },
  chlorophyll: { name: 'Chlorophyll (mg/m³)', unit: ' mg/m³' },
  wave_height: { name: 'Wave Height (m)', unit: ' m' },
};

function getColorScale(param, value) {
  if (value === null || value === undefined) return '#94a3b8'; // gray fallback
  
  // Generic deterministic thresholds mapping aesthetics strictly locally 
  // avoiding hardcoding values beyond visualization heuristics.
  if (param === 'temperature') {
     if (value < 20) return '#3b82f6';
     if (value < 25) return '#06b6d4';
     if (value < 30) return '#f59e0b';
     return '#ef4444';
  }
  if (param === 'wave_height') {
     if (value < 1.5) return '#00E5FF';
     if (value < 2.5) return '#00D1B2';
     return '#f43f5e';
  }
  if (param === 'salinity') {
     return '#6366f1';
  }
  // Default teal fallback
  return '#14b8a6';
}

export default function MapPanel({ latestData, activeParam, loading, selectedRegion, hasObservations }) {
  const mapRef = useRef(null);
  const mapInstanceRef = useRef(null);
  const markerLayerRef = useRef(null);
  const tileLayerRef = useRef(null);
  
  const [mounted, setMounted] = useState(false);
  const [mapMode, setMapMode] = useState('standard');

  useEffect(() => {
    setMounted(true);
  }, []);

  // Initialize Map Once
  useEffect(() => {
    if (!mounted || !mapRef.current) return;

    if (!mapInstanceRef.current) {
      const map = L.map(mapRef.current, {
        center: [15, 80],
        zoom: 3,
        zoomControl: true,
      });

      // Maintain explicit tile mapping configuration isolates
      const initialProvider = MAP_PROVIDERS['standard'];
      const layer = L.tileLayer(initialProvider.url, {
        attribution: initialProvider.attribution,
        noWrap: false
      }).addTo(map);

      tileLayerRef.current = layer;
      
      const pGroup = L.layerGroup().addTo(map);
      markerLayerRef.current = pGroup;

      mapInstanceRef.current = map;
    }

    return () => {
      // Don't arbitrarily destroy leaflet bindings dynamically between renders
    };
  }, [mounted]);

  // Handle Tile Provider Switching
  useEffect(() => {
     if (mapInstanceRef.current && tileLayerRef.current) {
        const provider = MAP_PROVIDERS[mapMode] || MAP_PROVIDERS['standard'];
        tileLayerRef.current.setUrl(provider.url);
     }
  }, [mapMode]);

  // Handle Markers Rendering exclusively mapping valid observation variables
  useEffect(() => {
    if (!mapInstanceRef.current || !markerLayerRef.current) return;
    
    // Clear preceding plots securely
    markerLayerRef.current.clearLayers();

    if (hasObservations && latestData && latestData.latitude !== undefined && latestData.longitude !== undefined) {
       const lat = latestData.latitude;
       const lng = latestData.longitude;
       
       let displayVal = latestData[activeParam];
       const paramMeta = PARAM_CONFIG[activeParam];
       const color = getColorScale(activeParam, displayVal);
       
       const marker = L.circleMarker([lat, lng], {
         fillColor: color,
         color: '#ffffff',
         weight: 2,
         fillOpacity: 0.8,
         radius: 10
       }).addTo(markerLayerRef.current);

       const formattedValue = displayVal !== null && displayVal !== undefined ? Number(displayVal).toFixed(2) : 'N/A';
       let timeStr = 'Invalid Date';
       try { 
         const d = new Date(latestData.timestamp);
         timeStr = d.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric', hour: '2-digit', minute: '2-digit', timeZoneName: 'short' }); 
       } catch(e){}

       marker.bindPopup(`
         <div style="font-family: inherit; color: #1e293b; padding: 4px;">
           <div style="font-weight: 600; font-size: 14px; margin-bottom: 6px; border-bottom: 1px solid #e2e8f0; padding-bottom: 4px;">
              ${paramMeta.name} <br/> 
              <span style="font-size: 16px; color: ${color};">${formattedValue}${paramMeta.unit}</span>
           </div>
           <div style="font-size: 12px; margin-bottom: 2px;"><b>Region:</b> ${selectedRegion}</div>
           <div style="font-size: 11px; color: #64748b;"><b>Updated:</b> ${timeStr}</div>
         </div>
       `);

       // Auto pan if requested
       mapInstanceRef.current.flyTo([lat, lng], 4, { duration: 1 });
    } else {
       // Reset center generic
       mapInstanceRef.current.setView([15, 80], 2);
    }
  }, [latestData, activeParam, hasObservations, selectedRegion]);

  if (!mounted) return null;

  const currentParamMeta = PARAM_CONFIG[activeParam];

  return (
    <div className="relative h-[600px] w-full rounded-2xl overflow-hidden border border-white/10 shadow-lg shadow-black/20 z-0 bg-[#0A1224]">
      {/* Loading Block overlay natively handled */}
      {loading && (
        <div className="absolute inset-0 z-[500] bg-[#0A1224]/80 backdrop-blur-sm flex items-center justify-center text-accentCyan">
           Fetching Map Coordinates...
        </div>
      )}
      
      {!loading && !hasObservations && (
        <div className="absolute inset-0 z-[500] bg-[#0A1224]/90 backdrop-blur-md flex flex-col items-center justify-center text-textSecondary">
           <span className="text-xl font-medium mb-1">No data available</span>
           <span className="text-sm">Observation pipelines hold 0 valid schemas intersecting this geography.</span>
        </div>
      )}

      {/* Leaflet Render Core */}
      <div ref={mapRef} style={{ height: '100%', width: '100%', background: '#0A1224' }}></div>

      {/* Map Satellite Toggles */}
      <div className="absolute bottom-6 left-6 z-[400] flex gap-2">
        <button
          onClick={() => setMapMode('standard')}
          className={`px-3 py-1.5 rounded-l-lg text-xs font-semibold transition-all shadow-md backdrop-blur-md border border-white/10 border-r-0 ${
            mapMode === 'standard' ? 'bg-accentCyan text-[#061226]' : 'bg-panel/80 text-textSecondary hover:bg-panel'
          }`}
        >
          STANDARD
        </button>
        <button
           disabled={!isSatelliteAvailable}
           onClick={() => setMapMode('satellite')}
           title={!isSatelliteAvailable ? 'Satellite imagery unavailable' : ''}
           className={`px-3 py-1.5 rounded-r-lg text-xs font-semibold transition-all shadow-md backdrop-blur-md border border-white/10 ${
            mapMode === 'satellite' ? 'bg-accentCyan text-[#061226]' : 'bg-panel/80 text-textSecondary hover:bg-panel'
           } ${!isSatelliteAvailable ? 'cursor-not-allowed opacity-50' : 'cursor-pointer'}`}
        >
          SATELLITE
        </button>
      </div>

      {/* Native Map Legends overlay targeting parameter limits securely */}
      {hasObservations && currentParamMeta && (
        <div className="absolute top-4 right-4 z-[400] bg-panel/90 backdrop-blur-md border border-white/10 rounded-xl px-4 py-3 shadow-lg pointer-events-none">
          <div className="text-xs text-textSecondary font-medium">Viewing</div>
          <div className="text-sm text-white font-medium">{currentParamMeta.name}</div>
        </div>
      )}
    </div>
  );
}
