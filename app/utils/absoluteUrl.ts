import { site } from '~/data/site'

/** Turns "/images/x.png" into a full URL. Social networks need absolute image links. */
export function absoluteUrl(path: string) {
  return new URL(path, site.url).href
}
