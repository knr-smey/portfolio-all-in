export interface Question {
  title: string
  body?: string
  action: string // the button that says yes
  danger?: boolean // red button, for things that can't be brought back
}

let answer: ((yes: boolean) => void) | undefined

/** Asks yes or no in a modal, instead of the browser's own popup. Render it once with <ConfirmHost />. */
export function useConfirm() {
  const question = useState<Question | null>('confirm', () => null)

  function reply(yes: boolean) {
    const done = answer
    answer = undefined
    question.value = null
    done?.(yes)
  }

  function ask(next: Question): Promise<boolean> {
    reply(false) // only one question at a time
    question.value = next
    return new Promise((resolve) => (answer = resolve))
  }

  return { question, ask, reply }
}
