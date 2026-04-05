import React, { useEffect, useRef, useState } from 'react';
import { ChevronDown, Map as MapIcon, Layers } from 'lucide-react';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';

// SVG Icon Data URIs to perfectly match colors without needing external images
const createPinMarker = (color) => {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="${color}" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="feather feather-map-pin"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"></path><circle cx="12" cy="10" r="3" fill="white"></circle></svg>`;
  return L.divIcon({
    html: `<div style="width:24px; height:24px; filter: drop-shadow(0px 4px 6px rgba(0,0,0,0.4));">${svg}</div>`,
    className: '',
    iconSize: [24, 24],
    iconAnchor: [12, 24]
  });
};

const mapMarkers = [
  { lat: -15.5, lng: 145.2, color: '#3b82f6' }, // blue
  { lat: -15.2, lng: 145.6, color: '#10b981' }, // emerald
  { lat: -15.8, lng: 145.3, color: '#a855f7' }, // purple
  { lat: -15.3, lng: 145.1, color: '#06b6d4' }, // cyan
  { lat: -15.6, lng: 145.5, color: '#f97316' }, // orange
  { lat: -15.1, lng: 145.8, color: '#10b981' }, // emerald
  { lat: -15.7, lng: 145.7, color: '#3b82f6' }, // blue
];

export default function MapArea() {
  const mapRef = useRef(null);
  const mapInstanceRef = useRef(null);
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  useEffect(() => {
    if (!mounted || !mapRef.current) return;

    if (!mapInstanceRef.current) {
      // Great Barrier Reef coordinates roughly, to show a cool satellite island/reef view
      const map = L.map(mapRef.current, {
        center: [-15.4, 145.4],
        zoom: 9,
        zoomControl: false,
        attributionControl: false
      });

      // Esri World Imagery (Satellite)
      L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
        maxZoom: 19,
      }).addTo(map);

      // Add markers
      mapMarkers.forEach(marker => {
        L.marker([marker.lat, marker.lng], {
          icon: createPinMarker(marker.color)
        }).addTo(map);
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

  return (
    <div className="relative h-full w-full min-h-[500px] rounded-2xl overflow-hidden border border-white/5 shadow-lg group bg-[#0A1224]">
      
      {mounted ? (
        <div ref={mapRef} className="absolute inset-0 z-0"></div>
      ) : (
        <div className="absolute inset-0 flex items-center justify-center text-textSecondary">Loading Map Engine...</div>
      )}

      {/* Overlay: Top Left Dropdown */}
      <div className="absolute top-4 left-4 z-[400] bg-[#0F2A4F]/80 backdrop-blur-md border border-accentCyan/20 rounded-xl px-4 py-2 flex items-center gap-2 shadow-lg cursor-pointer hover:bg-[#0F2A4F] transition-colors">
        <div className="flex flex-col">
          <span className="text-[10px] text-textSecondary uppercase tracking-wider font-semibold">View Mode</span>
          <span className="text-sm text-accentCyan font-medium">Satellite</span>
        </div>
        <ChevronDown size={16} className="text-accentCyan ml-2 opacity-80" />
      </div>

      {/* Overlay: Top Right Buttons */}
      <div className="absolute top-4 right-4 z-[400] flex gap-2">
        <button className="w-10 h-10 rounded-xl bg-[#0A1224]/80 backdrop-blur-md border border-white/10 flex items-center justify-center text-textSecondary hover:text-accentCyan hover:border-accentCyan/40 transition-colors shadow-lg">
          <MapIcon size={18} />
        </button>
        <button className="w-10 h-10 rounded-xl bg-[#0A1224]/80 backdrop-blur-md border border-white/10 flex items-center justify-center text-textSecondary hover:text-accentCyan hover:border-accentCyan/40 transition-colors shadow-lg">
          <Layers size={18} />
        </button>
      </div>

      {/* Overlay: Bottom Left Legend */}
      <div className="absolute bottom-4 left-4 z-[400] bg-[#0A1224]/90 backdrop-blur-md border border-white/10 rounded-xl p-4 shadow-xl">
        <div className="text-[11px] text-textSecondary font-medium mb-3 uppercase tracking-wider">Depth Scale (m)</div>
        <div className="space-y-2.5">
          <div className="flex items-center gap-3">
            <div className="w-4 h-2.5 rounded-sm bg-[#1e3a8a]"></div>
            <span className="text-xs text-textPrimary leading-none">0-50</span>
          </div>
          <div className="flex items-center gap-3">
            <div className="w-4 h-2.5 rounded-sm bg-[#2563eb]"></div>
            <span className="text-xs text-textPrimary leading-none">50-200</span>
          </div>
          <div className="flex items-center gap-3">
            <div className="w-4 h-2.5 rounded-sm bg-[#60a5fa]"></div>
            <span className="text-xs text-textPrimary leading-none">200-1000</span>
          </div>
          <div className="flex items-center gap-3">
            <div className="w-4 h-2.5 rounded-sm bg-[#22d3ee]"></div>
            <span className="text-xs text-textPrimary leading-none">1000+</span>
          </div>
        </div>
      </div>

    </div>
  );
}
