import React from 'react';
import { Fish } from 'lucide-react';

const identifiedSpecies = [
  {
    id: 1,
    scientificName: 'Amphiprion ocellaris',
    commonName: 'Clownfish',
    family: 'Pomacentridae',
    match: 98,
    tags: ['Coral Reefs', 'Tropical Waters'],
    image: 'https://images.unsplash.com/photo-1534043464124-3be32fe000c9?auto=format&fit=crop&q=80&w=800'
  },
  {
    id: 2,
    scientificName: 'Paracanthurus hepatus',
    commonName: 'Blue Tang',
    family: 'Acanthuridae',
    match: 95,
    tags: ['Indo-Pacific', 'Reef Systems'],
    image: 'https://images.unsplash.com/photo-1582967788606-a171c1080cb0?auto=format&fit=crop&q=80&w=800'
  },
  {
    id: 3,
    scientificName: 'Chelonia mydas',
    commonName: 'Green Sea Turtle',
    family: 'Cheloniidae',
    match: 90,
    tags: ['Coastal Waters', 'Seagrass Beds'],
    image: 'https://images.unsplash.com/photo-1437622368342-7a3d73a34c8f?auto=format&fit=crop&q=80&w=800'
  },
  {
    id: 4,
    scientificName: 'Manta birostris',
    commonName: 'Giant Manta Ray',
    family: 'Mobulidae',
    match: 86,
    tags: ['Open Ocean', 'Pelagic Zone'],
    image: 'https://images.unsplash.com/photo-1616896253457-418eb9d04423?auto=format&fit=crop&q=80&w=800'
  }
];

export default function SpeciesGrid() {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
      {/* Identified Species Cards */}
      {identifiedSpecies.map((species) => (
        <div key={species.id} className="bg-[#0A1224] rounded-2xl overflow-hidden border border-white/5 shadow-lg group hover:border-accentCyan/30 transition-colors">
          
          <div className="relative h-44 w-full overflow-hidden bg-[#061021]">
            <img 
              src={species.image} 
              alt={species.commonName} 
              className="w-full h-full object-cover transition-transform duration-700 group-hover:scale-105"
            />
            <div className="absolute top-3 right-3 bg-emerald-500 text-white text-[10px] font-bold px-2.5 py-1 rounded-full shadow-md z-10">
              {species.match}% match
            </div>
          </div>
          
          <div className="p-4 bg-[#0A1224]">
            <div className="text-[11px] text-accentCyan mb-1 font-medium">{species.scientificName}</div>
            <div className="text-lg font-semibold text-textPrimary leading-tight">{species.commonName}</div>
            <div className="text-[11px] text-textSecondary mt-1 mb-4">Family: {species.family}</div>
            
            <div className="flex flex-wrap gap-2">
              {species.tags.map(tag => (
                <span key={tag} className="bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 text-[10px] font-medium px-2 py-1 rounded">
                  {tag}
                </span>
              ))}
            </div>
          </div>
          
        </div>
      ))}

      {/* Pending / Empty Slots */}
      {[5, 6, 7, 8].map((id) => (
        <div key={id} className="bg-[#0A1224]/80 rounded-2xl overflow-hidden border border-white/5 shadow-lg flex flex-col">
          
          <div className="relative h-44 w-full bg-[#060D1A] flex items-center justify-center border-b border-white/5">
            <Fish size={40} className="text-white/10" strokeWidth={1} />
          </div>
          
          <div className="p-4 flex-1 flex flex-col">
            <div className="text-[11px] text-textSecondary mb-1">Species #{id}</div>
            <div className="text-sm font-medium text-textPrimary/40">Awaiting Classification</div>
            
            <div className="mt-auto pt-4">
              <span className="bg-white/5 text-white/40 text-[10px] font-medium px-2 py-1 rounded inline-block">
                Pending
              </span>
            </div>
          </div>
          
        </div>
      ))}
    </div>
  );
}
