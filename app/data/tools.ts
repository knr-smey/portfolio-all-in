export type ToolIconName = 'removebg' | 'palette' | 'gradient' | 'estimate'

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
    description: 'Remove the background from any photo in seconds. Runs in your browser, so your image is never uploaded.',
    icon: 'removebg',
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
