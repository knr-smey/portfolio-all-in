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
