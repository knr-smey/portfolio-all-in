# Public site content database

**PostgreSQL, Laravel and Nuxt**

Keep the homepage introduction in **Admin → Profile**. Give every editor the same image picker so you can upload a portrait, replace a project cover or reuse an image without editing code. Store text and image references in PostgreSQL. Store uploaded files in persistent storage.

**Implemented** — Laravel manages the public catalog in `content_entries`, `media_assets` and `entry_media`. The old `home_content` row is retained as a backup. Both home endpoints read or write Profile through the new tables.

## Using the dashboard

1. Open [Profile](http://localhost:3000/admin?section=profile) for the introduction, biography, portrait, social links and CV.
2. Upload an image in an editor or open [Media library](http://localhost:3000/admin?section=media) to register an existing site path or HTTPS image. Choose the file in an editor and enter alternative text. Uploading alone keeps the file private until an entry publishes it.
3. New projects, posts, skill groups and technologies start hidden. Choose a permanent slug, complete the required fields, check **Show on public site** and save. Positions sort from lowest to highest. Posts sort by date.
4. Reload the public site to see saved changes. Discarding an edit leaves new files in the library for reuse or deletion.


## What you can edit

| Admin area | Public content | Storage |
| --- | --- | --- |
| Profile | Availability, two-part headline, introduction, buttons, statistics, portrait, About biography, CV, email and social links | One `profile/main` entry |
| Experience and Education | Ordered dates, roles, places, descriptions and highlights | One `experience` or `education` row per entry |
| Skills | Group titles and skills, technology names and logos | One `skill_group` per group and one `technology` per logo |
| Projects | Cards, case studies, links, tags, covers and ordered screenshots | One `project` per case study |
| Share posts | Roadmaps, tips, news, links, cover and section illustrations | One `post` per article |
| Tools | Names, descriptions, icons, instructions and messages | One `tool` per registered tool |
| Site settings | Site name, navigation, footer, default sharing image, favicon and touch icon | One `site/main` entry |
| Page text | Section headings, button labels, contact form text, accessibility labels, errors and SEO defaults | One `page` per template |
| Media library | Uploads, existing site images, reusable files and a list of where each file appears | `media_assets` and `entry_media` |

Page text and Media library are separate admin sections. The homepage template owns section labels. Profile owns the actual introduction, so there is only one place to edit it.

## Relationships

```mermaid
erDiagram
    USERS o|--o{ CONTENT_ENTRIES : edits
    USERS o|--o{ MEDIA_ASSETS : uploads
    CONTENT_ENTRIES ||--o{ ENTRY_MEDIA : contains
    MEDIA_ASSETS ||--o{ ENTRY_MEDIA : supplies

    CONTENT_ENTRIES {
        bigint id PK
        text kind
        text slug
        jsonb data
        integer position
        boolean is_public
        bigint updated_by FK
    }
    ENTRY_MEDIA {
        bigint entry_id PK,FK
        text slot PK
        integer position PK
        bigint asset_id FK
        text alt
        text crop
    }
    MEDIA_ASSETS {
        bigint id PK
        text source
        text locator
        text mime_type
        bigint uploaded_by FK
    }
```

Each entry can use many files. Each file can appear in many entries. The **pair** `(kind, slug)` is unique. For example, two projects cannot share a slug, but a project and a post can.

## Table definitions

### 1. content_entries

One editable unit per row. Store fields that vary by content type in validated JSONB. Keep identity, order and visibility in columns so listings can filter and sort efficiently.

| Column | PostgreSQL type | Rules |
| --- | --- | --- |
| id | bigint | Generated identity, primary key |
| kind | text | Required, restricted to the kinds below |
| slug | text | Required, lowercase letters, numbers and single hyphens between words |
| data | jsonb | Required JSON object, validated by Laravel for this kind |
| position | integer | Required, default 0, nonnegative |
| is_public | boolean | Required, default false for new entries |
| updated_by | bigint | Nullable FK to users.id, set null on user deletion |
| created_at, updated_at | timestamptz | Required, UTC |

- Add a unique constraint on `(kind, slug)` and an index on `(kind, is_public, position, id)`.
- Enforce slug `main` for `profile` and `site`. Seed these once and allow updates only. Restrict page and tool slugs to templates registered in Nuxt.
- Save publishes edits immediately for visible entries. A hidden entry stays private until published. This simple model has no separate draft copy of a live entry or revision history.

#### JSON field contracts

| Kind | Fields in data | Media slots |
| --- | --- | --- |
| experience, education | period, title, place, optional description and highlights[] | None yet |
| timeline_list | Empty object, slug identifies the saved list | None |
| profile | availability, headline, soft, intro, primary, primaryLink, secondary, secondaryLink, stats[3], name, role, bio[], email, socials[{label,href}], cvLabel | portrait, cv |
| site | name, description, nav[{label,to,hideOnSmall}], footer, theme labels | logo, favicon, touch-icon, social-card |
| page | Template-specific text keyed by stable UI names, e.g. sections/work/title | social-card |
| skill_group | title, skills[] | None |
| technology | name, built-in icon key | logo |
| project | title, year, summary, tags[], url, repo, caseStudy{challenge,solution,result} | cover, gallery, social-card |
| post | type, title, summary, date, sections[{id,title,body,points[],links[]}] | cover, section-{id}, social-card |
| tool | name, description, icon key, static labels and instructions | icon, social-card |

Keep the current Profile field names for the introduction. Each stat has a label and a nullable string value. A null value uses the automatic count for that position. Preserve explicit values such as `0` and `3+`. Count visible technologies and tools. Keep the career start year as the current default until an editable year is needed.

Use stable section IDs for article images so reordering paragraphs keeps the correct illustrations. Sort posts by ISO date descending, then ID. Other lists use position, then ID. Keep executable tool logic, component selection, route definitions and message formatting in code. Dynamic messages that need arguments remain in code.

### 2. media_assets

One row per original file. A replacement creates a new row so other uses of the original stay intact.

| Column | PostgreSQL type | Rules |
| --- | --- | --- |
| id | bigint | Generated identity, primary key |
| source | text | Required, one of bundled, upload or external |
| locator | text | Required, unique together with source |
| original_name | text | Optional display name |
| mime_type | text | Required for uploads, nullable for legacy external links |
| bytes | bigint | Positive when known |
| width, height | integer | Positive pixels when known, null for documents |
| uploaded_by | bigint | Nullable FK to users.id, set null on user deletion |
| created_at, updated_at | timestamptz | Required, UTC |

| Source | Example locator | How the browser gets the file |
| --- | --- | --- |
| bundled | /images/hero-photo-outline.webp | Existing Nuxt public path |
| upload | portraits/7f3c1a.webp | Laravel resolves a generated storage key to a public delivery URL |
| external | https://example.org/portrait.webp | Existing validated HTTPS URL, loaded directly by the browser |

Compose mounts the `portfolio_media` volume at `/app/storage/app/private` in Laravel. Include it in backups alongside PostgreSQL. Files written only inside a container disappear on rebuild. Preserve the existing bundled assets during migration.

### 3. entry_media

One row per placement. A portrait and a project cover can use the same file with different descriptions and cropping.

| Column | PostgreSQL type | Rules |
| --- | --- | --- |
| entry_id | bigint | FK to content_entries.id, cascade on entry deletion |
| slot | text | Required, allowed by the entry kind |
| position | integer | Required, default 0, nonnegative |
| asset_id | bigint | Required FK to media_assets.id, restrict deletion |
| alt | text | Required for informative images, empty for decorative images, null for documents |
| crop | text | Optional validated object position, e.g. left top or center |

Use primary key `(entry_id, slot, position)`. Allow multiple positions only for gallery. All single-image slots use position 0. Index `asset_id` for the media library's usage list. Reorder a gallery in one transaction by replacing its placement rows.

## Example · changing the portrait

| Table | Example row |
| --- | --- |
| content_entries | id 1 · profile · main · public |
| media_assets | id 12 · bundled · /images/hero-photo-outline.webp |
| media_assets | id 27 · upload · portraits/7f3c1a.webp |
| entry_media | entry 1 · portrait · position 0 · asset 12 · Portrait of Rak Smey |

1. In Profile, select the uploaded file with ID 27 and enter its alternative text.
2. On Save, Laravel validates the profile and file, then updates the entry and portrait placement in one transaction. The placement now points to 27.
3. The public API resolves the file location. For compatibility, the existing homepage can still receive the following fields inside its `home` object.

```json
{
  "headline": "I’m a creative developer",
  "soft": "who builds for the web.",
  "photo": "/api/media/27",
  "alt": "Portrait of Rak Smey"
}
```

The example shows only the changed portion of the response. File 12 remains available wherever else it is used. Reverting the portrait means selecting file 12 again.

## Publishing and access

- **Public reads** return only visible entries and their public placements. Serve uploaded files through a route such as `GET /api/media/{id}` that checks for a visible placement. Keep unpublished uploads private. Bundled and external files are already publicly accessible.
- **Admin writes** use the existing Laravel session and CSRF protection. Validate each kind, reject unknown fields and unsafe URLs, and render text as escaped text. Use authenticated previews for unpublished files.
- **Upload checks** inspect file contents and enforce size and pixel limits. Accept JPEG, PNG and WebP for images and PDF only for CVs. Keep existing trusted SVG icons bundled. Generate storage keys on the server. Block deletion while any placement still references the file.
- **Nuxt and Caddy** load the public catalog from `GET /api/content`. The browser applies the saved text, images and page metadata. Caddy serves the Nuxt client shell for project and post detail URLs so new slugs work between builds. Static HTML, crawler previews and generated sitemaps still use build-time defaults. Visibility controls publication through the API. Do not use them to protect information already shipped in static files.
- **Availability** — if the API is offline, the browser can show bundled defaults. A successful empty list remains empty. Dynamic content requires JavaScript.
- **Admin API** — authenticated `GET /api/admin/content` includes hidden entries. Create with POST and edit or delete by ID with PUT or DELETE. Use `/api/admin/media` for uploads, listing, preview and removal. Limit uploads to 8 MB and images to 25 megapixels.

## Migration history

The [timeline migration](../backend-laravel/database/migrations/2026_12_29_010000_move_timelines_to_content_entries.php) copies each saved item into an ordered public row with a stable UUID slug, then drops the old table. A private `timeline_list` row marks each saved list, even when empty. Until the first save, Nuxt uses the defaults in `about.ts`. The public endpoint omits hidden rows. Authenticated editors load all rows from `GET /api/admin/timeline` and save each list via `PUT /api/admin/timeline/{kind}`. Rollback reconstructs the original lists and refuses to discard other content types or expose hidden entries.

The [media migration](../backend-laravel/database/migrations/2026_12_29_020000_create_content_media.php) imports the [versioned snapshot](../backend-laravel/database/seeders/content-v1.json) once. It uses saved Profile values before bundled defaults. New Laravel containers run migrations on startup. Restarts do not reseed edited content.

The snapshot was generated from the Nuxt data files with `node scripts/content-seed.mjs`. Changes to an installed site belong in the dashboard. For future schema changes, add another migration instead of rewriting an applied snapshot. Back up PostgreSQL and the media volume together before a deployment.
