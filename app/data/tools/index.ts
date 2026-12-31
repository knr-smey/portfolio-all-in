// The tools list: one entry per tool page (/tools/<slug>). Add a tool here, then register its
// component in app/pages/tools/[slug].vue. The chart and Trade Learn have their own pages instead.

export type ToolIconName = 'removebg' | 'video' | 'subtitle' | 'chart' | 'learn'

export interface Tool {
  image?: string
  socialCard?: string
  slug: string
  name: string
  description: string
  icon: ToolIconName
}

export const tools: Tool[] = [
  {
    slug: 'remove-bg',
    name: 'Background remover',
    description: 'Remove the background from a photo in seconds and download a transparent PNG.',
    icon: 'removebg',
  },
  {
    slug: 'video-downloader',
    name: 'Video downloader',
    description: 'Paste a link from TikTok, YouTube or Facebook, then download the video or its audio.',
    icon: 'video',
  },
  {
    slug: 'subtitle-generator',
    name: 'Subtitle generator',
    description: 'Drop a video with voiceover and generate timed subtitles in Khmer and other languages.',
    icon: 'subtitle',
  },
  {
    slug: 'chart',
    name: 'Chart',
    description: 'Live Bitcoin and gold charts with buy and sell signals, key levels and a backtest. For learning only.',
    icon: 'chart',
  },
  {
    slug: 'trade-learn',
    name: 'Trade Learn',
    description: 'Learn trading in simple English: short lessons, quizzes, a position size calculator and an honest strategy test with fake money.',
    icon: 'learn',
  },
]

export function findTool(slug: string) {
  return tools.find((t) => t.slug === slug)
}
