// The tools list: one entry per tool page (/tools/<slug>). Add a tool here, then register its
// component in app/pages/tools/[slug].vue. The chart has its own page instead,
// with Trade Learn (/tools/trade-learn) in its menu.

export type ToolIconName = 'removebg' | 'video' | 'subtitle' | 'chart'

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
    description: 'Live Bitcoin and gold charts with signals and a backtest, plus trading lessons for beginners. For learning only.',
    icon: 'chart',
  },
]

export function findTool(slug: string) {
  return tools.find((t) => t.slug === slug)
}
