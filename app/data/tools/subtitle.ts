// Text for the subtitle generator (components/tools/subtitle/).

export interface SubtitleLanguage {
  code: string
  label: string
}

// Khmer first and pre-selected as a target: most voiceovers on this site are Khmer, so
// "transcribe to Khmer" (no translation needed) is the single most common case.
export const subtitleLanguages: SubtitleLanguage[] = [
  { code: 'khm', label: 'Khmer' },
  { code: 'eng', label: 'English' },
  { code: 'tha', label: 'Thai' },
  { code: 'vie', label: 'Vietnamese' },
  { code: 'zho', label: 'Chinese' },
  { code: 'fra', label: 'French' },
]

export const subtitleText = {
  dropTitle: 'Drop a video with voiceover',
  dropHint: 'or click to choose a file',
  dropLimits: (maxMb: number) => `MP4, MOV or WebM · up to ${maxMb} MB`,
  changeFile: 'Choose another video',
  sourceLabel: 'Voiceover language',
  targetLabel: 'Generate subtitles in',
  generate: 'Generate subtitles',
  generating: 'Generating…',
  stages: {
    audio: 'Extracting audio…',
    transcribe: (lang: string) => `Transcribing (${lang})…`,
    translate: (lang: string) => `Translating → ${lang}…`,
    done: 'Done',
  },
  demoNote: 'Preview build: these are sample captions so you can try the layout. Transcription and translation aren’t wired up to a model yet.',
  track: (lang: string) => `${lang} track`,
  downloadSrt: (lang: string) => `Download ${lang} .srt`,
  downloadAll: 'Download all (.zip)',
  noCues: 'No captions yet — pick your languages and generate.',
  duration: 'Duration',
  cues: 'Lines',
  reset: 'Start over',
  errors: {
    type: 'That file type isn’t supported — use MP4, MOV or WebM.',
    size: (maxMb: number) => `That file is over ${maxMb} MB.`,
  },
}
