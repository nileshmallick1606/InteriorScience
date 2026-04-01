// Room types with display labels
export const ROOM_TYPES = [
  { value: 'BATHROOM', label: 'Bathroom', icon: 'bath' },
  { value: 'KITCHEN', label: 'Kitchen', icon: 'cooking-pot' },
  { value: 'BEDROOM', label: 'Bedroom', icon: 'bed' },
  { value: 'LIVING_ROOM', label: 'Living Room', icon: 'sofa' },
  { value: 'DINING_ROOM', label: 'Dining Room', icon: 'utensils' },
  { value: 'BALCONY', label: 'Balcony', icon: 'sun' },
  { value: 'UTILITY', label: 'Utility', icon: 'wrench' },
  { value: 'CUSTOM', label: 'Custom', icon: 'plus' },
] as const;

// Renovation categories with sub-categories
export const RENOVATION_CATEGORIES = [
  {
    value: 'CIVIL',
    label: 'Civil & Structural',
    subCategories: ['Wall Layout', 'Flooring', 'False Ceiling', 'Painting', 'Plastering'],
  },
  {
    value: 'FURNISHINGS',
    label: 'Furnishings',
    subCategories: ['Furniture', 'Curtains', 'Lighting', 'Decor', 'Upholstery'],
  },
  {
    value: 'BATHROOM',
    label: 'Bathroom Fittings',
    subCategories: ['Tiles', 'Sanitary Ware', 'Shower', 'Vanity', 'Fixtures'],
  },
  {
    value: 'KITCHEN',
    label: 'Kitchen',
    subCategories: ['Cabinets', 'Countertops', 'Backsplash', 'Appliances', 'Sink'],
  },
  {
    value: 'ELECTRICAL',
    label: 'Electrical',
    subCategories: ['Switches', 'Fixtures', 'Wiring', 'Fan Points', 'Automation'],
  },
  {
    value: 'OTHER',
    label: 'Other',
    subCategories: ['Modular Storage', 'Balcony', 'Pooja Room', 'Study', 'Custom'],
  },
] as const;

export const MAX_UPLOAD_SIZE_BYTES = 20 * 1024 * 1024; // 20MB
export const MAX_UPLOAD_SIZE_LABEL = '20MB';
export const SUPPORTED_IMAGE_TYPES = ['image/jpeg', 'image/png'] as const;
export const OUTPUT_IMAGE_FORMAT = 'webp' as const;
export const MAX_IMAGE_DIMENSION = 2048;
export const THUMBNAIL_WIDTH = 400;

export const FREE_TIER_LIMITS = {
  maxProjects: 3,
  maxGenerationsPerDay: 10,
  maxUploadsPerDay: 50,
} as const;

export const PRO_TIER_LIMITS = {
  maxProjects: Infinity,
  maxGenerationsPerDay: 100,
  maxUploadsPerDay: 500,
} as const;

export const DEFAULT_CURRENCY = 'INR';
