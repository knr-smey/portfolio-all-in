// Only the browser updates the shipped defaults. Never mutate shared imports on the server.
import { site, sections, contactFormText, caseStudyText, errorText } from '~/data/site'
import { profile } from '~/data/profile'
import { about } from '~/data/about'
import { techStack } from '~/data/techStack'
import { projects, type Project } from '~/data/projects'
import { posts, sortedPosts, postTypes, sharePageText, type Post } from '~/data/share'
import { tools, type Tool } from '~/data/tools'
import { toolsPageText } from '~/data/tools/page'
import { removeBgText } from '~/data/tools/removeBg'
import { videoText } from '~/data/tools/video'
import { subtitleText } from '~/data/tools/subtitle'
import { chartText } from '~/data/tools/chart'

const icons = new Map(techStack.map(tech => [tech.name, tech]))
const pages: Record<string, object> = {
  home: { sections, contactFormText, about }, work: caseStudyText,
  share: { postTypes, sharePageText }, tools: toolsPageText, errors: errorText,
}
const messages: Record<string, object> = { removebg: removeBgText, video: videoText, subtitle: subtitleText, chart: chartText }

// Only replace known leaf strings. Formatting functions stay in the tool components.
function labels(target: object, values: Record<string, string>) {
  for (const [path, value] of Object.entries(values)) {
    const parts = path.split('/')
    const key = parts.pop()!
    let node: any = target
    for (const part of parts) node = node && Object.hasOwn(node, part) ? node[part] : null
    if (node && Object.hasOwn(node, key) && typeof node[key] === 'string') node[key] = value
  }
}

function applyCatalog(rows: CatalogEntry[]) {
  const list = (kind: string) => rows.filter(row => row.kind === kind)
  const file = (row: CatalogEntry, slot: string) => row.media.find(m => m.slot === slot)
  const main = list('profile')[0]!
  const portrait = file(main, 'portrait')!
  const settings = list('site')[0]!
  Object.assign(site, settings.data, { logo: file(settings, 'logo')?.url })
  Object.assign(homeDefaults, main.data, { photo: portrait.url, alt: portrait.alt })
  Object.assign(profile, { email: main.data.email, socials: main.data.socials, name: main.data.name, role: main.data.role })
  Object.assign(about, { bio: main.data.bio, cvLabel: main.data.cvLabel, cvUrl: file(main, 'cv')?.url ?? '',
    skills: list('skill_group').map(row => row.data) })
  for (const row of list('page')) if (pages[row.slug]) labels(pages[row.slug]!, row.data)

  techStack.splice(0, techStack.length, ...list('technology').map(row => ({
    ...icons.get(row.data.icon), name: row.data.name, logo: file(row, 'logo')?.url,
    icon: icons.get(row.data.icon)?.icon ?? { path: '', hex: '888888', stroke: true as const },
  })))
  projects.splice(0, projects.length, ...list('project').map(row => {
    const cover = file(row, 'cover')!
    const gallery = row.media.filter(m => m.slot === 'gallery')
    return { ...row.data, slug: row.slug, cover: cover.url, coverPosition: cover.crop,
      screenAlts: [cover, ...gallery].map(m => m.alt), socialCard: file(row, 'social-card')?.url,
      caseStudy: { ...row.data.caseStudy, gallery: gallery.map(m => m.url) } } as Project
  }))
  posts.splice(0, posts.length, ...list('post').map(row => ({
    ...row.data, slug: row.slug, cover: file(row, 'cover'), socialCard: file(row, 'social-card')?.url,
    sections: row.data.sections.map((section: { id: string }) => ({ ...section, image: file(row, 'section-' + section.id) })),
  } as Post)))
  sortedPosts.splice(0, sortedPosts.length, ...[...posts].sort((a, b) => b.date.localeCompare(a.date)))
  tools.splice(0, tools.length, ...list('tool').map(row => {
    labels(messages[row.data.icon]!, row.data.labels)
    return { ...row.data, slug: row.slug, image: file(row, 'icon')?.url, socialCard: file(row, 'social-card')?.url } as Tool
  }))
  profile.stats[1]!.value = techStack.length
  profile.stats[2]!.value = tools.length
}

export default defineNuxtPlugin(async app => {
  const ready = useState('catalog-ready', () => false)
  const catalog = useState<CatalogEntry[]>('public-catalog', () => [])
  const failed = useState('catalog-failed', () => false)
  const load = async () => {
    try {
      const rows = await $fetch<CatalogEntry[]>('/api/content', { retry: 0, timeout: 6000 })
      if (!Array.isArray(rows) || !rows.some(row => row.kind === 'profile')) throw new Error('Incomplete catalog')
      applyCatalog(rows)
      catalog.value = rows
      failed.value = false
      ready.value = true
    } catch (error) {
      failed.value = true
      console.warn('Could not load public content. Using the bundled defaults.', error)
    }
  }
  addRouteMiddleware('refresh-public-catalog', async (to, from) => {
    if (from.path.startsWith('/admin') && !to.path.startsWith('/admin')) await load()
  }, { global: true })
  if (app.payload.serverRendered) app.hook('app:mounted', load)
  else await load()
})
