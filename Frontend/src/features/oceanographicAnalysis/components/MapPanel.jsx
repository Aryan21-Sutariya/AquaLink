import React, { useEffect, useRef, useState } from 'react';
import { ChevronDown } from 'lucide-react';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';

const mockStations = [
  { id: 1, lat: 19.0760, lng: 72.8777, temp: 28, name: "Mumbai Coast" },
  { id: 2, lat: 15.2993, lng: 74.1240, temp: 26, name: "Goa Station" },
  { id: 3, lat: 12.9141, lng: 74.8560, temp: 27, name: "Mangalore" },
  { id: 4, lat: 9.9312, lng: 76.2673, temp: 29, name: "Kochi" },
  { id: 5, lat: 8.5241, lng: 76.9366, temp: 25, name: "Trivandrum" },
  { id: 6, lat: 13.0827, lng: 80.2707, temp: 23, name: "Chennai Coast" },
  { id: 7, lat: 17.6868, lng: 83.2185, temp: 24, name: "Visakhapatnam" },
  { id: 8, lat: 21.2787, lng: 86.7723, temp: 22, name: "Bhubaneswar" },
  { id: 9, lat: 22.5726, lng: 88.3639, temp: 21, name: "Kolkata Coast" },
  { id: 10, lat: 20.2961, lng: 85.8245, temp: 19, name: "Odisha Deep" },
];

const getColorByTemp = (temp) => {
  if (temp < 20) return '#3b82f6';
  if (temp < 24) return '#06b6d4';
  if (temp < 27) return '#f59e0b';
  return '#ef4444';
};

export default function MapPanel() {
  const mapRef = useRef(null);
  const mapInstanceRef = useRef(null);
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  useEffect(() => {
    if (!mounted || !mapRef.current) return;

    if (!mapInstanceRef.current) {
      const map = L.map(mapRef.current, {
        center: [15, 80],
        zoom: 5,
        zoomControl: false,
      });

      L.tileLayer('https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png', {
        attribution: '&copy; CartoDB'
      }).addTo(map);

      // Random markers
      for(let i=0; i<50; i++) {
        const lat = 8 + Math.random() * 15;
        const lng = 68 + Math.random() * 20;
        const temp = 18 + Math.random() * 12;
        L.circleMarker([lat, lng], {
          fillColor: getColorByTemp(temp),
          color: 'white',
          weight: 1.5,
          fillOpacity: 0.7,
          radius: 6 + Math.random() * 10
        }).addTo(map);
      }

      // Main stations
      mockStations.forEach(station => {
        const marker = L.circleMarker([station.lat, station.lng], {
          fillColor: getColorByTemp(station.temp),
          color: 'white',
          weight: 2,
          fillOpacity: 0.8,
          radius: 8
        }).addTo(map);

        marker.bindPopup(`
          <div class="p-1">
            <div class="font-semibold text-gray-800">${station.name}</div>
            <div class="text-gray-600 text-sm">Temperature: ${station.temp}°C</div>
            <div class="text-gray-600 text-sm">Status: Active</div>
          </div>
        `);
      });

      mapInstanceRef.current = map;
    }

    return () => {
      if (mapInstanceRef.current) {
        mapInstanceRef.current.remove();
        mapInstanceRef.current = null;
      }
    };
  }, [mounted]);

  if (!mounted) {
    return <div className="h-[600px] bg-[#0A1224] border border-white/5 rounded-2xl flex items-center justify-center text-textSecondary">Loading Map...</div>;
  }

  return (
    <div className="relative h-[600px] w-full rounded-2xl overflow-hidden border border-white/10 shadow-lg shadow-black/20 group z-0">
      <div ref={mapRef} style={{ height: '100%', width: '100%', background: '#1e293b' }}></div>

      {/* Top Left Dropdown Overlay */}
      <div className="absolute top-4 left-4 z-[400] bg-panel/90 backdrop-blur-md border border-white/10 rounded-xl px-4 py-2 flex items-center gap-2 shadow-lg cursor-pointer hover:bg-panel transition-colors">
        <div className="flex flex-col">
          <span className="text-[10px] text-textSecondary uppercase tracking-wider font-semibold">Parameter</span>
          <span className="text-sm text-accentCyan font-medium">Temperature</span>
        </div>
        <ChevronDown size={16} className="text-textSecondary ml-2" />
      </div>

      {/* Top Right Legend Overlay */}
      <div className="absolute top-4 right-4 z-[400] bg-panel/90 backdrop-blur-md border border-white/10 rounded-xl px-4 py-3 shadow-lg">
        <div className="text-xs text-textSecondary mb-2 font-medium">Temperature (°C)</div>
        <div className="space-y-2">
          <div className="flex items-center gap-2">
            <div className="w-3 h-3 rounded-full bg-blue-500 border border-white/20"></div>
            <span className="text-xs text-textPrimary">18-20</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-3 h-3 rounded-full bg-cyan-500 border border-white/20"></div>
            <span className="text-xs text-textPrimary">21-23</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-3 h-3 rounded-full bg-amber-500 border border-white/20"></div>
            <span className="text-xs text-textPrimary">24-26</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-3 h-3 rounded-full bg-red-500 border border-white/20"></div>
            <span className="text-xs text-textPrimary">27+</span>
          </div>
        </div>
      </div>
    </div>
  );
}
