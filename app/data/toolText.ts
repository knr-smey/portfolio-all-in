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
  dropHintTouch: 'or tap to choose a photo',
  dropLimits: (mb: number) => `PNG, JPG or WebP · up to ${mb} MB`,
  privacy: 'A small copy of your image is sent to our server to find the subject, then deleted. Nothing is stored.',
  bestFor: 'Works best with a clear subject on a plain background.',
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
  sourcesTitle: 'More ways to add an image',
  camera: { title: 'Take a photo', hint: 'Open your camera and snap one now' },
  gallery: { title: 'Photo library', hint: 'Pick from your phone gallery or files' },
  clipboard: { title: 'Paste from clipboard', hint: 'Copied an image? Paste it here' },
  link: { title: 'From a link', hint: 'Paste the address of an image', placeholder: 'https://example.com/photo.jpg', load: 'Load' },
  clipboardEmpty: 'No image found on the clipboard. Copy an image first, then try again.',
  clipboardBlocked: 'Your browser blocked clipboard access. Press Ctrl/⌘ + V on this page instead.',
  linkInvalid: 'Please enter a full image link starting with https://',
  linkBlocked: 'That website doesn’t allow its images to be loaded here. Save the image to your device, then upload it.',
}
