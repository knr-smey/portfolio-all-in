// All prices for the Project estimate tool. Change the numbers here.

export interface PriceRange {
  min: number
  max: number
}

export interface ProjectType extends PriceRange {
  id: string
  label: string
  /** Pages included in the base price */
  includedPages: number
  weeks: number
}

export interface Extra extends PriceRange {
  id: string
  label: string
  weeks: number
}

export const pricing = {
  currency: 'USD',
  projectTypes: [
    { id: 'landing', label: 'Landing page', min: 800, max: 1500, includedPages: 1, weeks: 1 },
    { id: 'portfolio', label: 'Portfolio site', min: 1500, max: 3000, includedPages: 3, weeks: 2 },
    { id: 'business', label: 'Business website', min: 2500, max: 5000, includedPages: 5, weeks: 3 },
    { id: 'shop', label: 'Online shop', min: 4000, max: 8000, includedPages: 6, weeks: 5 },
  ] satisfies ProjectType[],
  /** Price for each page above the included pages */
  extraPage: { min: 150, max: 300 } satisfies PriceRange,
  /** Weeks added for every 4 extra pages */
  weeksPerFourPages: 1,
  extras: [
    { id: 'motion', label: '3D and motion', min: 1200, max: 3000, weeks: 2 },
    { id: 'cms', label: 'CMS (edit content yourself)', min: 600, max: 1200, weeks: 1 },
    { id: 'copy', label: 'Copywriting', min: 300, max: 800, weeks: 1 },
  ] satisfies Extra[],
  rush: {
    id: 'rush',
    label: 'Rush delivery',
    /** Multiplies the total price */
    priceMultiplier: 1.3,
    /** Multiplies the total weeks */
    weeksMultiplier: 0.6,
  },
}

export const estimateText = {
  typeLabel: 'Project type',
  pagesLabel: 'Number of pages',
  extrasLabel: 'Extras',
  rangeLabel: 'Estimated price',
  weeksLabel: 'Estimated time',
  weeks: (n: number) => `${n} ${n === 1 ? 'week' : 'weeks'}`,
  breakdown: 'Breakdown',
  item: 'Item',
  price: 'Price',
  extraPages: (n: number) => `${n} extra ${n === 1 ? 'page' : 'pages'}`,
  rushNote: (pct: number) => `+${pct}% for faster delivery`,
  send: 'Send me this estimate',
  prefill: {
    greeting: 'Hi Rak Smey, I’d like to talk about a project.',
    type: 'Type',
    pages: 'Pages',
    extras: 'Extras',
    none: 'none',
    estimate: (range: string, weeks: string) => `Estimate: ${range}, about ${weeks}`,
  },
  disclaimer: 'This is a rough guide. Every project is different, so I’ll confirm the final price after a short call.',
}
