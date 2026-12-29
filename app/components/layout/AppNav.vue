<script setup lang="ts">
import { site } from '~/data/site'

const { theme, toggle } = useTheme()
const themeLabel = computed(() => (theme.value === 'light' ? site.themeToDark : site.themeToLight))

// A thin line under the bar once the page has scrolled, so it separates from the content
const scrolled = ref(false)
function onScroll() {
  scrolled.value = window.scrollY > 8
}
onMounted(() => {
  onScroll()
  window.addEventListener('scroll', onScroll, { passive: true })
})
onBeforeUnmount(() => window.removeEventListener('scroll', onScroll))

// Clicking the name on the home page scrolls back to the top (the router ignores a link to
// the page you're already on). It also clears a #section from the address bar.
const route = useRoute()
const router = useRouter()
function onLogoClick(e: MouseEvent) {
  if (route.path !== '/') return
  e.preventDefault()
  window.scrollTo({ top: 0, behavior: prefersReducedMotion() ? 'auto' : 'smooth' })
  if (route.hash) router.replace({ path: '/', hash: '' })
}
</script>

<template>
  <header class="nav" :class="{ 'is-scrolled': scrolled }">
    <div class="container nav__inner">
      <NuxtLink to="/" class="logo" @click="onLogoClick"><img v-if="site.logo" :src="site.logo" height="32" :alt="site.name" /><template v-else>{{ site.name }}</template></NuxtLink>

      <nav aria-label="Main">
        <ul class="links">
          <li v-for="link in site.nav" :key="link.to" :class="{ 'hide-small': link.hideOnSmall }">
            <NuxtLink :to="link.to">{{ link.label }}</NuxtLink>
          </li>
          <li>
            <button type="button" class="theme" :aria-label="themeLabel" :title="themeLabel" @click="toggle">
              <!-- Moon in light mode (go dark), sun in dark mode (go light) -->
              <svg v-if="theme === 'light'" viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor"
                stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8Z" />
              </svg>
              <svg v-else viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="2"
                stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <circle cx="12" cy="12" r="4" />
                <path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4" />
              </svg>
            </button>
          </li>
        </ul>
      </nav>
    </div>
  </header>
</template>

<style scoped>
.nav {
  position: fixed;
  inset: 0 0 auto;
  z-index: 50;
  padding-top: env(safe-area-inset-top);
  background: var(--bg);
  border-bottom: 1px solid transparent;
  transition: border-color 0.2s;
}

.nav.is-scrolled {
  border-bottom-color: var(--line);
}

.nav__inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  height: var(--nav-h);
}

.logo {
  font-family: var(--font-display);
  font-weight: 600;
  font-size: 0.95rem;
  letter-spacing: -0.01em;
  text-decoration: none;
  white-space: nowrap;
}

.links {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 0;
  list-style: none;
}

.links a {
  display: block;
  padding: 8px 12px;
  font-size: 0.9rem;
  font-weight: 500;
  text-decoration: none;
  color: var(--muted);
  transition: color 0.2s;
}

.links a:hover,
.links a.router-link-exact-active:not([href*='#']) {
  color: var(--fg);
}

.theme {
  display: grid;
  place-items: center;
  width: 36px;
  height: 36px;
  margin-left: 4px;
  border: 1px solid var(--line);
  border-radius: 50%;
  background: transparent;
  color: var(--muted);
  transition: color 0.2s, border-color 0.2s;
}

.theme:hover {
  color: var(--fg);
  border-color: var(--muted);
}

@media (max-width: 559px) {
  .hide-small {
    display: none;
  }

  .links a {
    padding: 8px 5px;
  }
}

/* Very small phones: everything a little tighter so the menu still fits */
@media (max-width: 359px) {
  .nav__inner {
    gap: 8px;
  }

  .logo,
  .links a {
    font-size: 0.8rem;
  }

  .links {
    gap: 0;
  }
}
</style>
