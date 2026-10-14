// Text for the tool pages and the palette / gradient tools.

export const toolsPageText = {
  title: 'Free tools',
  intro: 'Small, fast tools that run right in your browser. No sign-up. Every setting is saved in the link, so you can share it.',
  back: '← All tools',
  copyLink: 'Copy link',
  linkCopied: 'Link copied',
}

export const paletteText = {
  baseLabel: 'Base colour',
  harmonyLabel: 'Harmony',
  harmonies: {
    analogous: 'Analogous',
    complementary: 'Complementary',
    triadic: 'Triadic',
    monochrome: 'Monochrome',
  },
  shuffle: 'Shuffle',
  shuffleHint: 'or press Space',
  copyHex: (hex: string) => `Copy ${hex}`,
  copied: (hex: string) => `${hex} copied`,
  lock: 'Lock colour',
  unlock: 'Unlock colour',
}

export const gradientText = {
  typeLabel: 'Type',
  types: { linear: 'Linear', radial: 'Radial', conic: 'Conic' },
  angleLabel: 'Angle',
  stopsLabel: 'Colours',
  stopLabel: (n: number) => `Colour ${n}`,
  positionLabel: (n: number) => `Colour ${n} position`,
  addStop: 'Add colour',
  removeStop: 'Remove',
  presetsLabel: 'Presets',
  previewLabel: 'Gradient preview',
  copyCss: 'Copy CSS',
  cssCopied: 'CSS copied',
}

export const gradientPresets = [
  { name: 'Aurora', type: 'linear', angle: 135, stops: [['#8fe3ff', 0], ['#b9a6ff', 50], ['#ffb38a', 100]] },
  { name: 'Sunset', type: 'linear', angle: 90, stops: [['#ff6b6b', 0], ['#ffb38a', 100]] },
  { name: 'Ocean', type: 'radial', angle: 0, stops: [['#8fe3ff', 0], ['#1b1f35', 100]] },
  { name: 'Candy', type: 'conic', angle: 45, stops: [['#ff9ad5', 0], ['#b9a6ff', 50], ['#ff9ad5', 100]] },
  { name: 'Forest', type: 'linear', angle: 160, stops: [['#5ee6a0', 0], ['#0f3d3e', 100]] },
] as const

export const removeBgText = {
  dropTitle: 'Drop an image here',
  dropHint: 'or click to choose · paste with Ctrl/⌘ + V',
  dropLimits: (mb: number) => `PNG, JPG or WebP · up to ${mb} MB`,
  privacy: 'Your image never leaves your device: everything runs in your browser.',
  firstRun: 'The first time, the AI model downloads once (about 40–80 MB) and is then cached.',
  downloading: 'Downloading AI model',
  working: 'Removing background…',
  errorType: 'Please choose a PNG, JPG or WebP image.',
  errorSize: (mb: number) => `That image is too big. Please use one under ${mb} MB.`,
  errorFailed: 'Something went wrong while removing the background. Please try another image.',
  original: 'Original',
  result: 'Result',
  compareLabel: 'Drag to compare original and result',
  backgroundLabel: 'Background',
  backgrounds: { transparent: 'Transparent', white: 'White', black: 'Black', custom: 'Custom' },
  customColorLabel: 'Custom background colour',
  download: 'Download PNG',
  another: 'Try another image',
}
