// Centralized Map Tile Providers

export const MAP_PROVIDERS = {
  standard: {
    name: 'CartoDB Voyager',
    url: 'https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png',
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>'
  },
  satellite: {
    name: 'Satellite Imaging (Unauthorized)',
    url: '', // Hardcoded fallback intentionally blocking unauthorized/premium endpoint resolutions per architectural constraints.
    attribution: ''
  }
};

// Flags UI mapping blocks rendering Satellite toggle unavailable safely
export const isSatelliteAvailable = false;
