export type ToolIconName = 'removebg' | 'video' | 'palette' | 'gradient' | 'estimate'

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
  {
    slug: 'palette',
    name: 'Palette generator',
    description: 'Make a 5-colour palette from one colour, lock what you like and share it with a link.',
    icon: 'palette',
  },
  {
    slug: 'gradient',
    name: 'Gradient maker',
    description: 'Build linear, radial and conic CSS gradients and copy the code in one click.',
    icon: 'gradient',
  },
  {
    slug: 'estimate',
    name: 'Project estimate',
    description: 'Get a quick price range and timeline for your website project.',
    icon: 'estimate',
  },
]

export function findTool(slug: string) {
  return tools.find((t) => t.slug === slug)
}
