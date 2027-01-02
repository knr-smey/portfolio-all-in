<script setup lang="ts">
import { isToolSection, type ToolSlug } from '~/data/admin'

const toolIcons = { 'remove-bg': 'removebg', 'video-downloader': 'video', 'subtitle-generator': 'subtitle', chart: 'chart' } as const
const paths = {
  trade: 'M3 3v18h18M6 15l5-6 4 3 6-8M16 4h5v5',
  website: 'M3 4h18v16H3zM3 9h18M9 9v11',
  close: 'M6 6l12 12M18 6 6 18',
  overview: 'M4 4h7v7H4zM13 4h7v4h-7zM13 11h7v9h-7zM4 14h7v6H4z',
  experience: 'M4 8h16v11H4zM9 8V5h6v3M4 13h16',
  education: 'm2 9 10-5 10 5-10 5zM6 11.5V17c3 2.5 9 2.5 12 0v-5.5',
  profile: 'M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8ZM4 20c1-4 4-5.500 8-5.500s7 1.500 8 5.500',
  technology: 'M4 4h16v13H4zM8 21h8M12 17v4',
  availability: 'M3 7h4m4 0h10M3 17h10m4 0h4M7 4h4v6H7zM13 14h4v6h-4z',
  tools: 'M3 8h18v12H3zM8 8V4h8v4M3 13h18M12 11v4',
  paper: 'M3 3v18h18M6 15l5-6 4 3 6-8',
  btc: 'M9 6h5a3 3 0 0 1 0 6H9zM9 12h6a3 3 0 0 1 0 6H9zM7 6h2M7 18h2M11 3v3M14 3v3M11 18v3M14 18v3',
  gold: 'M8 5h8l2 6H6zM4 13h6l2 6H2zM14 13h6l2 6H12z',
  pages: 'M6 3h12v18H6zM9 8h6M9 12h6M9 16h4',
  media: 'M3 4h18v16H3zM3 17l5-6 4 4 3-3 6 6M15 8h1',
  skills: 'm8 7-5 5 5 5M16 7l5 5-5 5',
  posts: 'M6 3h9l4 4v14H6zM9 12h7M9 16h7',
  projects: 'M3 6h6l2 2h10v11H3z',
  site: 'M14 4h6v6M20 4l-9 9M19 14v5H5V5h5',
  theme: 'M21 12.800A9 9 0 1 1 11.200 3a7 7 0 0 0 9.800 9.800Z',
  logout: 'M10 4H5v16h5M15 8l4 4-4 4M19 12H9',
  lock: 'M5 11h14v9H5zM8 11V8a4 4 0 0 1 8 0v3M12 15v1.500',
  eye: 'M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12ZM12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6Z',
  eyeOff: 'M10 5.200A10 10 0 0 1 12 5c6 0 10 7 10 7a18 18 0 0 1-3 3.700M6 6.800A18 18 0 0 0 2 12s4 7 10 7a10 10 0 0 0 5-1.400M10 10a3 3 0 0 0 4 4M3 3l18 18',
  menu: 'M4 7h16M4 12h16M4 17h16',
} as const

defineProps<{ name: keyof typeof paths | ToolSlug }>()
</script>

<template>
  <ToolIcon v-if="isToolSection(name)" :name="toolIcons[name]" width="18" height="18" />
  <svg v-else viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.7"
    stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
    <path :d="paths[name]" />
  </svg>
</template>
