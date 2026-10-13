/** Message text handed from a tool (e.g. the estimate) to the contact form. */
export function useContactPrefill() {
  return useState<string>('contact-prefill', () => '')
}
