// Centralized Map Tile Providers

export const MAP_PROVIDERS = {
  standard: {
    name: 'OpenStreetMap',
    url: 'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
  },
  satellite: {
    name: 'Satellite Imaging (Unauthorized)',
    url: '', // Hardcoded fallback intentionally blocking unauthorized/premium endpoint resolutions per architectural constraints.
    attribution: ''
  }
};

// Flags UI mapping blocks rendering Satellite toggle unavailable safely
export const isSatelliteAvailable = false;
