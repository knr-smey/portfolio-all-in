export interface CountdownParts {
  days: number
  hours: number
  minutes: number
  seconds: number
}

/** Ticks once a second after mount. `parts` stays null on the server so the HTML matches on hydration. */
export function useNewYearCountdown(target: Date) {
  const now = ref<number | null>(null)
  let timer: ReturnType<typeof setInterval> | undefined

  onMounted(() => {
    now.value = Date.now()
    timer = setInterval(() => (now.value = Date.now()), 1000)
  })
  onBeforeUnmount(() => clearInterval(timer))

  const left = computed(() => (now.value === null ? null : Math.max(0, target.getTime() - now.value)))

  const parts = computed<CountdownParts | null>(() => {
    if (left.value === null) return null
    const total = Math.floor(left.value / 1000)
    return {
      days: Math.floor(total / 86400),
      hours: Math.floor(total / 3600) % 24,
      minutes: Math.floor(total / 60) % 60,
      seconds: total % 60,
    }
  })

  const finished = computed(() => left.value === 0)

  return { parts, finished }
}
