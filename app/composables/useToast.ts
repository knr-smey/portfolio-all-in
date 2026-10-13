export interface Toast {
  id: number
  message: string
}

const DURATION = 2200
let nextId = 0

/** Small shared toast queue. Render it once with <ToastHost />. */
export function useToast() {
  const toasts = useState<Toast[]>('toasts', () => [])

  function show(message: string) {
    const id = ++nextId
    toasts.value = [...toasts.value, { id, message }]
    setTimeout(() => {
      toasts.value = toasts.value.filter((t) => t.id !== id)
    }, DURATION)
  }

  return { toasts, show }
}
