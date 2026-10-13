<script setup lang="ts">
import { estimateText as text, pricing } from '~/data/pricing'

const MIN_PAGES = 1
const MAX_PAGES = 20

const query = useRoute().query
const typeId = ref(pricing.projectTypes.find((t) => t.id === queryString(query.type))?.id ?? pricing.projectTypes[1]!.id)
const pages = ref(clamp(Number(queryString(query.pages)) || 3, MIN_PAGES, MAX_PAGES))
const extraIds = ref<string[]>(
  (queryString(query.extras) ?? '').split(',').filter((id) => pricing.extras.some((e) => e.id === id)),
)
const rush = ref(queryString(query.rush) === '1')

const money = new Intl.NumberFormat('en-US', { style: 'currency', currency: pricing.currency, maximumFractionDigits: 0 })
const range = (min: number, max: number) => `${money.format(min)} – ${money.format(max)}`

const estimate = computed(() => {
  const type = pricing.projectTypes.find((t) => t.id === typeId.value)!
  const rows: { label: string; min: number; max: number }[] = [{ label: type.label, min: type.min, max: type.max }]
  let weeks = type.weeks

  const extraPages = Math.max(0, pages.value - type.includedPages)
  if (extraPages > 0) {
    rows.push({
      label: text.extraPages(extraPages),
      min: extraPages * pricing.extraPage.min,
      max: extraPages * pricing.extraPage.max,
    })
    weeks += Math.ceil(extraPages / 4) * pricing.weeksPerFourPages
  }

  for (const extra of pricing.extras) {
    if (!extraIds.value.includes(extra.id)) continue
    rows.push({ label: extra.label, min: extra.min, max: extra.max })
    weeks += extra.weeks
  }

  let min = rows.reduce((sum, r) => sum + r.min, 0)
  let max = rows.reduce((sum, r) => sum + r.max, 0)

  if (rush.value) {
    const m = pricing.rush.priceMultiplier
    rows.push({
      label: `${pricing.rush.label} (${text.rushNote(Math.round((m - 1) * 100))})`,
      min: Math.round(min * (m - 1)),
      max: Math.round(max * (m - 1)),
    })
    min = Math.round(min * m)
    max = Math.round(max * m)
    weeks = Math.max(1, Math.round(weeks * pricing.rush.weeksMultiplier))
  }

  return { type, rows, min, max, weeks }
})

watch([typeId, pages, extraIds, rush], () => {
  replaceQuery({
    type: typeId.value,
    pages: String(pages.value),
    extras: extraIds.value.join(','),
    rush: rush.value ? '1' : '0',
  })
})

const prefill = useContactPrefill()
async function sendEstimate() {
  const e = estimate.value
  const t = text.prefill
  const extras = pricing.extras.filter((x) => extraIds.value.includes(x.id)).map((x) => x.label)
  if (rush.value) extras.push(pricing.rush.label)
  prefill.value = [
    t.greeting,
    '',
    `${t.type}: ${e.type.label}`,
    `${t.pages}: ${pages.value}`,
    `${t.extras}: ${extras.join(', ') || t.none}`,
    t.estimate(range(e.min, e.max), text.weeks(e.weeks)),
  ].join('\n')
  await navigateTo('/#contact')
}
</script>

<template>
  <div class="estimate">
    <form class="form" @submit.prevent>
      <div class="field">
        <label for="estimate-type">{{ text.typeLabel }}</label>
        <select id="estimate-type" v-model="typeId" class="input">
          <option v-for="t in pricing.projectTypes" :key="t.id" :value="t.id">{{ t.label }}</option>
        </select>
      </div>

      <div class="field">
        <label for="estimate-pages">{{ text.pagesLabel }}: {{ pages }}</label>
        <input id="estimate-pages" v-model.number="pages" type="range" :min="MIN_PAGES" :max="MAX_PAGES" />
      </div>

      <fieldset class="field extras">
        <legend>{{ text.extrasLabel }}</legend>
        <label v-for="extra in pricing.extras" :key="extra.id" class="check">
          <input v-model="extraIds" type="checkbox" :value="extra.id" />
          {{ extra.label }}
        </label>
        <label class="check">
          <input v-model="rush" type="checkbox" />
          {{ pricing.rush.label }}
        </label>
      </fieldset>
    </form>

    <div class="result card">
      <div class="totals">
        <div>
          <p class="eyebrow">{{ text.rangeLabel }}</p>
          <p class="total" aria-live="polite">{{ range(estimate.min, estimate.max) }}</p>
        </div>
        <div>
          <p class="eyebrow">{{ text.weeksLabel }}</p>
          <p class="total">{{ text.weeks(estimate.weeks) }}</p>
        </div>
      </div>

      <table class="table">
        <caption class="visually-hidden">{{ text.breakdown }}</caption>
        <thead>
          <tr>
            <th scope="col">{{ text.item }}</th>
            <th scope="col">{{ text.price }}</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in estimate.rows" :key="row.label">
            <td>{{ row.label }}</td>
            <td>{{ range(row.min, row.max) }}</td>
          </tr>
        </tbody>
      </table>

      <p class="note">{{ text.disclaimer }}</p>
      <button type="button" class="btn btn--primary" @click="sendEstimate">{{ text.send }}</button>
    </div>
  </div>
</template>

<style scoped>
.estimate {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1.2fr);
  gap: 24px;
  align-items: start;
}

.form {
  display: grid;
  gap: 20px;
}

input[type='range'] {
  width: 100%;
  min-height: 32px;
  accent-color: var(--accent);
}

.extras {
  gap: 4px;
  padding: 0;
  border: 0;
}

.check {
  display: flex;
  align-items: center;
  gap: 10px;
  min-height: 44px;
  font-family: var(--font-body) !important;
  font-size: 1rem !important;
  color: var(--fg) !important;
  cursor: pointer;
}

.check input {
  width: 20px;
  height: 20px;
  accent-color: var(--accent);
}

.result {
  display: grid;
  gap: 20px;
  padding: 24px;
}

.totals {
  display: flex;
  flex-wrap: wrap;
  gap: 16px 40px;
}

.total {
  font-family: var(--font-display);
  font-size: clamp(1.3rem, 4vw, 1.8rem);
  font-weight: 600;
}

.table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.95rem;
}

.table th,
.table td {
  padding: 10px 0;
  border-bottom: 1px solid var(--line);
  text-align: left;
}

.table th {
  font-family: var(--font-mono);
  font-size: 0.75rem;
  font-weight: 500;
  color: var(--muted);
  text-transform: uppercase;
}

.table td:last-child,
.table th:last-child {
  text-align: right;
  white-space: nowrap;
  padding-left: 12px;
}

.note {
  color: var(--muted);
  font-size: 0.9rem;
}

.result .btn {
  justify-self: start;
}

@media (max-width: 819px) {
  .estimate {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
