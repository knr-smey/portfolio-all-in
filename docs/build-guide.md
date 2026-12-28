# Rak Smey Portfolio · Build Guide

A step-by-step guide to build your portfolio with **Nuxt + Three.js (TresJS) + GSAP**.

## How to use this guide

1. Do the steps **in order**. Don't start a step until the checklist of the one before it passes.
2. Each step has two parts:
   - **You do:** commands you run yourself in the terminal.
   - **Prompt:** text you copy and paste into your AI coding assistant (Claude Code, Cursor, Copilot, etc.).
3. Save the **Project context** below as a file in your project. Most AI coding tools read it automatically, and it keeps every answer consistent.
4. After each step, commit to Git so you can always go back:
   ```bash
   git add . && git commit -m "Step X done"
   ```

---

## Step 0 · Project context

Save this as `CLAUDE.md` (for Claude Code) or `AGENTS.md` (for other tools) in the project root after Step 1 creates the folder. If your tool doesn't read files automatically, paste it at the start of each new chat.

```markdown
# Project: Rak Smey Portfolio

## About
Personal portfolio for Rak Smey, a [YOUR ROLE, e.g. designer & creative developer].
The site shows my work and offers free tools that visitors can use and share.

## Goals
- Impress visitors with a 3D particle portrait of my face built with Three.js.
- Show 3–6 projects, each with its own case study page.
- Offer free tools, each on its own page with a shareable link.
- Load fast and work well on phones.

## Tech stack
- Nuxt (latest), TypeScript, Vue 3 Composition API with <script setup>
- 3D: three + @tresjs/nuxt (TresJS)
- Animation: GSAP + ScrollTrigger
- Styling: plain CSS with CSS variables (no UI library)
- Hosting: Vercel

## Design tokens
- Background #0c0e18, surface #141729, surface-2 #1b1f35, line #2a2f4b
- Text #eceaf4, muted text #9c9cb8
- Accent cyan #8fe3ff, violet #b9a6ff, warm peach #ffb38a
- Fonts (Google Fonts): Unbounded (headings), Manrope (body), JetBrains Mono (labels, code)
- Dark theme only. Rounded corners 18px for cards, 999px for buttons.

## Rules
- Mobile first. Must work at 375px wide with no horizontal scroll.
- Respect prefers-reduced-motion: no big animations, show a still image instead of 3D.
- 3D scene must load after the page text (lazy, client only), never block first paint.
- Keep components small. One component per file.
- Keep all text content in /data files, not hard-coded in components.
- Accessible: real buttons and links, visible focus, alt text on images.
```

---

## Step 1 · Set up the project

**Goal:** a running Nuxt site on your computer with all libraries installed.

### You do

**1. Install the tools** (skip any you already have):
- **Node.js** LTS version 20 or newer: https://nodejs.org
- **Git**: https://git-scm.com
- **VS Code**: https://code.visualstudio.com, plus the **Vue (Official)** extension

Check they work:
```bash
node -v
git -v
```

**2. Create the project:**
```bash
npm create nuxt@latest raksmey-portfolio
```
If that command fails, use this instead:
```bash
npx nuxi@latest init raksmey-portfolio
```
When it asks questions: choose **npm** as package manager, and **yes** to initialize a Git repository.

**3. Install the libraries:**
```bash
cd raksmey-portfolio
npm install three @tresjs/nuxt gsap
npm install -D @types/three
```

**4. Start the dev server:**
```bash
npm run dev
```
Open http://localhost:3000. You should see the Nuxt welcome page.

**5. Save the Project context** from Step 0 as `CLAUDE.md` in this folder.

### Prompt

```text
Read CLAUDE.md for project context.

Set up the base of my Nuxt portfolio project:

1. In nuxt.config.ts:
   - Register the '@tresjs/nuxt' module.
   - Add the Google Fonts Unbounded (400, 600, 800), Manrope (400, 500, 600, 700)
     and JetBrains Mono (400, 500) through app.head links, with preconnect.
   - Set the default page title to "Rak Smey" and a meta description:
     "Designer & creative developer. Portfolio and free tools."
   - Load a global stylesheet at assets/css/main.css.

2. Create assets/css/main.css with:
   - All design tokens from CLAUDE.md as CSS variables on :root
     (--bg, --surface, --surface-2, --line, --fg, --muted, --accent, --violet,
     --warm, --font-display, --font-body, --font-mono, --radius).
   - A small reset (box-sizing, margin 0, images max-width 100%).
   - body uses --bg background, --fg text, Manrope font, 16px, line-height 1.6.
   - A visible :focus-visible outline using --accent.
   - A prefers-reduced-motion block that disables animations and transitions.

3. Replace the welcome page: set up app.vue with <NuxtLayout><NuxtPage /></NuxtLayout>,
   create layouts/default.vue with a <slot />, and pages/index.vue with a
   temporary heading "Rak Smey — coming soon" using the display font.
   If this project uses the app/ folder (Nuxt 4 structure), put these files inside app/.

4. Create empty folders with a .gitkeep file: components/three, components/sections,
   components/tools, composables, data, public/images.

5. Tell me the final folder tree, and anything I need to run.
Do not build any other features yet.
```

### Checklist
- [ ] `npm run dev` runs with no errors in the terminal
- [ ] http://localhost:3000 shows "Rak Smey — coming soon" in the Unbounded font on a dark background
- [ ] `CLAUDE.md` is in the project root
- [ ] Commit: `git add . && git commit -m "Step 1: project setup"`

---

## Step 2 · Layout and navigation

**Goal:** the shell every page shares: top navigation, footer, custom cursor.

### Prompt

```text
Read CLAUDE.md for project context.

Build the site shell:

1. components/AppNav.vue: fixed top bar. Left: a logo "Rak Smey" with a small glowing
   cyan dot. Right: a pill-shaped group of links: Work (/#work), Tools (/tools),
   Contact (/#contact). Glassy background with backdrop blur. Add the top safe-area
   inset to its padding. On screens under 420px, hide the "Work" link.

2. components/AppFooter.vue: a top border, "© {current year} Rak Smey" on the left,
   "Built with Nuxt & Three.js" on the right. Wraps on small screens.

3. components/CustomCursor.vue: a 38px ring that follows the mouse with easing
   (lerp 0.18) plus a 6px cyan dot that follows exactly. The ring grows to 76px over
   links, buttons, inputs and elements with class "card". Use mix-blend-mode: difference.
   Only show on devices with (hover: hover) and (pointer: fine). Client only.

4. composables/useMagnet.ts: a composable that makes an element move slightly toward
   the cursor on hover (x * 0.25, y * 0.35) and return on leave. Disabled for
   reduced motion and touch devices.

5. Use all of these in layouts/default.vue. Main content is centered,
   max-width 1120px, side padding 24px (16px under 420px).

Keep the default browser cursor visible; the custom cursor is an extra layer.
```

### Checklist
- [ ] Nav stays at the top when scrolling
- [ ] Custom cursor works on desktop and is hidden on your phone
- [ ] No horizontal scroll at 375px wide (test with browser DevTools phone mode)
- [ ] Commit

---

## Step 3 · The 3D particle face background

**Goal:** your face made of glowing 3D particles behind the hero.

### You do: prepare your photo

1. Choose a front-facing photo, shoulders up, good even lighting.
2. Remove the background (free: https://www.remove.bg) and download it as **PNG with a transparent background**.
3. Crop it to a square and resize it to **512 × 512 px**.
4. Save it as `public/images/face.png`.
5. Also save a normal compressed version as `public/images/face-still.webp` (used as a fallback).

### Prompt

```text
Read CLAUDE.md for project context.

Build a 3D particle portrait from public/images/face.png using TresJS and a custom shader.

1. composables/useFaceParticles.ts:
   - Load the image into an offscreen canvas and read its pixels.
   - Sample a grid (step of 3px on desktop, 5px on screens under 820px).
   - Skip pixels with alpha below 40 or brightness below 0.08.
   - For each kept pixel create a particle:
     - target position: x and y from the pixel (centered, scaled to about 4 units tall),
       z = brightness * 0.6 so lighter areas come forward and the face has depth.
     - color: mix the pixel brightness with the accent colors
       (dark → violet #b9a6ff, mid → cyan #8fe3ff, highlights → warm #ffb38a).
     - a random "scatter" position inside a sphere of radius 8.
     - a random value 0–1 for per-particle variation.
   - Return typed arrays ready for a BufferGeometry.

2. components/three/FaceParticles.vue (TresJS):
   - THREE.Points with a ShaderMaterial, additive blending, depthWrite false.
   - Uniforms: uTime, uIntro (0→1), uScroll (0→1), uMouse (vec2 in world space),
     uPixelRatio, uSize.
   - Vertex shader:
     - Position = mix(scatter, target, smoothstep(intro)) so on load the particles
       fly in and form the face over about 2.2 seconds (animate uIntro with GSAP, ease power3.out).
     - Gentle idle motion: small sin/cos offsets using uTime and the random value.
     - Mouse repel: particles within radius 0.9 of uMouse are pushed away from it
       (stronger when closer), then spring back smoothly.
     - Scroll dissolve: as uScroll goes 0→1, particles drift outward toward their
       scatter position and fade.
     - Point size scales with distance (size attenuation) and uPixelRatio.
   - Fragment shader: soft round glowing dot (discard outside radius 0.5,
     smooth falloff), multiplied by the particle color.
   - The whole portrait slowly turns toward the mouse (rotation y = mouse.x * 0.35,
     x = mouse.y * 0.2, smoothed with lerp).

3. components/three/HeroScene.vue:
   - TresCanvas, fixed full screen behind all content (z-index 0, pointer-events none),
     transparent background, dpr max 2.
   - PerspectiveCamera at z = 7, fov 38.
   - Add a faint star field of about 1200 points (700 on mobile) that rotates slowly.
   - Desktop: portrait placed to the right of the hero text (x ≈ 2.2).
     Under 820px: centered and higher, scaled 0.75, and the canvas opacity 0.55
     so the text stays readable.
   - Read window scroll with a passive listener and pass progress to uScroll
     (0 at top, 1 after one screen height).
   - Lower the canvas opacity to 0.35 after the hero so it doesn't hurt reading.

4. Loading and fallbacks:
   - Render HeroScene inside <ClientOnly> and load it with a lazy/async component,
     so the hero text appears first.
   - If WebGL is not available, or prefers-reduced-motion is on, show
     public/images/face-still.webp instead, softly faded into the background.
   - Pause rendering when the tab is hidden.

5. Show the result on pages/index.vue behind the temporary heading.

Target: 60fps on a mid-range laptop and smooth on a recent phone.
Explain where I can tweak particle density, size and colors.
```

### Checklist
- [ ] Particles fly in and form your face when the page loads
- [ ] Particles push away from the mouse and return
- [ ] Face breaks apart when you scroll down
- [ ] Works on your phone (fewer particles, still smooth)
- [ ] With "reduce motion" turned on in your OS settings, you see the still photo
- [ ] Commit

> **Tip:** if your face is hard to recognize, try a photo with stronger light on one side, or change the sampling step from 3 to 2 (more particles, slower).

---

## Step 4 · Home page sections

**Goal:** hero text, work grid, tools preview, contact.

### You do: write your content
Create `data/profile.ts`, `data/projects.ts` and `data/tools.ts` yourself, or let the prompt create them with placeholders that you replace later. For each project, have ready: title, year, one-sentence description, 2–4 tags, a cover image (put it in `public/images/work/`).

### Prompt

```text
Read CLAUDE.md for project context.

Build the home page sections. Keep all text in data files.

1. Data files (TypeScript, exported typed constants):
   - data/profile.ts: name "Rak Smey", role, short intro (2 sentences), email,
     social links (GitHub, LinkedIn, Dribbble, Behance), stats
     (projects shipped, happy clients, free tools).
   - data/projects.ts: array of projects with slug, title, year, summary, tags,
     cover image path, accent color, and a case study object
     (challenge, solution, result, gallery image paths). Add 4 placeholder projects.
   - data/tools.ts: array of tools with slug, name, one-line description, icon name.
     Tools: palette (Palette generator), gradient (Gradient maker),
     estimate (Project estimate).

2. components/sections/HeroSection.vue:
   - Eyebrow with a pulsing green "open for work" dot.
   - Headline "I build websites that move." The words slide up from a mask one by one
     on load (stagger 0.1s). The last two words have a cyan → violet → peach gradient.
   - Intro paragraph, then two buttons using useMagnet: "See my work" (/#work)
     and "Try the free tools" (/tools).
   - Stats that count up from 0 when they first appear (GSAP, 1.6s).
   - Size the hero to its content, not 100vh.

3. components/sections/WorkSection.vue (id="work"):
   - Two-column grid of project cards (one column under 820px).
   - Each card: cover image, title, year, summary, tags, links to /work/[slug].
   - 3D tilt toward the cursor on hover (max 10°) with a soft light that follows
     the mouse (radial gradient using CSS variables --mx and --my).

4. components/sections/ToolsPreview.vue: cards for each tool linking to /tools/[slug].

5. components/sections/ContactSection.vue (id="contact"):
   - Big heading "Let's make something people remember."
   - Email shown as selectable text with a "Copy email" button (clipboard API,
     show a small toast "Email copied").
   - Social links.

6. composables/useReveal.ts: GSAP ScrollTrigger that slides elements up 40px and fades
   them in as they enter the viewport. Only for elements below the first screen.
   Disabled for reduced motion.

7. Assemble everything in pages/index.vue.
```

### Checklist
- [ ] All sections show with your real name
- [ ] Headline animation plays once on load
- [ ] Cards tilt on hover
- [ ] Copy email works
- [ ] Commit

---

## Step 5 · Project case study pages

### Prompt

```text
Read CLAUDE.md for project context.

Create pages/work/[slug].vue:
- Find the project in data/projects.ts by slug. If not found, show a 404 with
  createError.
- Layout: large title, year and tags, cover image, then sections Challenge,
  Solution, Result, and an image gallery.
- At the bottom: "Next project" link that loops to the first project.
- A smooth page transition between pages (fade + slight slide, 0.4s) using
  Nuxt page transitions.
- Set the page title and meta description with useSeoMeta for each project.
- Lazy-load gallery images with width and height set to avoid layout shift.
```

### Checklist
- [ ] Clicking a card opens its case study
- [ ] A wrong URL like /work/abc shows a 404 page
- [ ] Commit

---

## Step 6 · Free tools

**Goal:** working tools, each with its own shareable page.

### Prompt

```text
Read CLAUDE.md for project context.

Build the free tools. Each tool runs fully in the browser (no backend).

1. pages/tools/index.vue: grid of all tools from data/tools.ts.

2. pages/tools/[slug].vue: loads the matching tool component, sets SEO meta
   (title, description, og:title, og:description) so shared links look good,
   and shows a "Copy link" button that copies the current page URL.

3. components/tools/PaletteGenerator.vue:
   - Base color input + harmony select (analogous, complementary, triadic, monochrome).
   - 5 swatches. Click a swatch to copy its hex. Each swatch has a lock button.
   - Shuffle button, and Space key shuffles (only when focus is not in an input).
   - Text on each swatch is dark or light depending on its luminance.
   - Save the current palette in the URL query (?colors=...) so a shared link
     opens the same palette.

4. components/tools/GradientMaker.vue:
   - 2 or 3 color stops, type (linear, radial, conic), angle slider, presets.
   - Live preview and the CSS code with a "Copy CSS" button.
   - Save the settings in the URL query so the link can be shared.

5. components/tools/ProjectEstimate.vue:
   - Project type, number of pages (1–20), extras (3D and motion, CMS,
     copywriting, rush delivery).
   - Shows a price range, a week estimate and a breakdown table.
   - Put all prices in data/pricing.ts so I can change them easily.
   - Button "Send me this estimate" that scrolls to the contact form
     and pre-fills the message with the estimate.

6. Use a shared composables/useToast.ts for all "copied" messages.
```

### Checklist
- [ ] Each tool works at /tools/palette, /tools/gradient, /tools/estimate
- [ ] Copying a tool link and opening it in a new tab shows the same settings
- [ ] Commit

---

## Step 7 · Contact form that emails you

### You do
1. Create a free account at https://resend.com and get an API key.
2. Create a file `.env` in the project root:
   ```bash
   RESEND_API_KEY=your_key_here
   CONTACT_TO_EMAIL=your_real_email@example.com
   ```
3. Make sure `.env` is listed in `.gitignore` (never commit your key).
4. Install: `npm install resend`

### Prompt

```text
Read CLAUDE.md for project context.

Add a working contact form:
- server/api/contact.post.ts: validate name, email and message
  (required, email format, message 10–2000 characters), then send an email with
  the Resend SDK to CONTACT_TO_EMAIL, using runtimeConfig for the keys.
  Add a hidden honeypot field to block spam bots. Return clear error messages.
- Add the form to ContactSection.vue: name, email, message, send button.
  Show a loading state, a success message "Thanks! I'll reply within 2 days.",
  and readable errors next to the fields.
- Register RESEND_API_KEY and CONTACT_TO_EMAIL in runtimeConfig in nuxt.config.ts.
```

### Checklist
- [ ] Sending the form delivers an email to your inbox
- [ ] Empty or wrong fields show errors
- [ ] Commit (check `.env` is NOT in the commit)

---

## Step 8 · Speed, SEO and polish

### Prompt

```text
Read CLAUDE.md for project context.

Prepare the site for launch:
1. Install and configure @nuxt/image. Use <NuxtImg> for all images with webp format,
   sizes and lazy loading below the fold.
2. Add a favicon, apple-touch-icon and a default social share image
   (public/og-image.png, 1200x630) referenced in useSeoMeta.
3. Add a sitemap and robots.txt (use @nuxtjs/sitemap and @nuxtjs/robots or the
   simplest current option).
4. Make sure the 3D canvas does not delay Largest Contentful Paint.
5. Check every page for: one h1, alt text, focus styles, color contrast,
   no horizontal scroll at 375px.
6. Give me a list of anything still slow or broken.
```

### You do
- Build and test the production version:
  ```bash
  npm run build
  npm run preview
  ```
- Run Lighthouse in Chrome DevTools. Aim for 90+ in Performance, Accessibility, Best Practices and SEO.
- Commit.

---

## Step 9 · Go live

### You do
1. Create a new repository on https://github.com and push:
   ```bash
   git remote add origin https://github.com/YOUR_USERNAME/raksmey-portfolio.git
   git branch -M main
   git push -u origin main
   ```
2. Go to https://vercel.com, sign in with GitHub, click **Add New → Project**, and import the repository. Vercel detects Nuxt automatically.
3. In the Vercel project **Settings → Environment Variables**, add `RESEND_API_KEY` and `CONTACT_TO_EMAIL`.
4. Deploy. Every `git push` to `main` now updates the live site.
5. Optional: buy a domain (for example `raksmey.tech`) and add it in **Settings → Domains**.

### Checklist
- [ ] Site works on the live URL
- [ ] Contact form works on the live site
- [ ] Shared tool links show a nice preview when pasted into Telegram, Facebook or LinkedIn

---

## Step 10 (optional, later) · Python for heavy tools

Only add this if a tool needs server power, such as removing photo backgrounds, converting files or AI features.

### Prompt

```text
Read CLAUDE.md for project context.

Create a separate Python service in a folder /api-python using FastAPI for the tool
[DESCRIBE THE TOOL]. Include: requirements.txt, main.py with one endpoint,
CORS allowing only my site domain, file size limits, and a Dockerfile.
Explain how to deploy it on Render or Railway, and update the Nuxt tool page to
call it through a Nuxt server route (so the Python URL stays private).
```

---

## When something goes wrong

Paste this to your AI assistant with the error:

```text
Read CLAUDE.md for project context.
I'm on Step [NUMBER]. I ran [COMMAND or ACTION] and got this error:

[PASTE THE FULL ERROR]

Explain what caused it in simple words, then fix it. Don't change unrelated files.
```

**Common fixes**
- **Blank 3D canvas:** open the browser console (F12) and copy the first red error to your AI.
- **"window is not defined":** the 3D or cursor code must be inside `<ClientOnly>` or `onMounted`.
- **Port 3000 is busy:** run `npm run dev -- --port 3001`.
- **Strange install errors:** delete `node_modules` and `package-lock.json`, then run `npm install` again.