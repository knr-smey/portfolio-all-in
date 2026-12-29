export interface Placement {
  asset: number
  slot: string
  url: string
  alt: string
  crop?: string | null
}

export interface CatalogEntry {
  id?: number
  kind: string
  slug: string
  position: number
  isPublic: boolean
  data: Record<string, any>
  media: Placement[]
}

export interface LibraryAsset {
  id: number
  name: string
  url: string
  pdf: boolean
  source: string
  uses: { kind: string; slug: string; slot: string }[]
}
