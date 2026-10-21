// The tools list: one entry per tool page (/tools/<slug>). Add a tool here, then register its
// component in app/pages/tools/[slug].vue.

export type ToolIconName = 'removebg' | 'video'

export interface Tool {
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
]

export function findTool(slug: string) {
  return tools.find((t) => t.slug === slug)
}
