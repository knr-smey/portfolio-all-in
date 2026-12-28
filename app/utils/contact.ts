// Contact form checks. Laravel checks again with the same limits (backend-laravel/app/Http/Requests/ContactRequest.php).

export interface ContactInput {
  name: string
  email: string
  message: string
  /** Honeypot: hidden field that real people leave empty */
  company?: string
}

export type ContactField = 'name' | 'email' | 'message'
export type ContactErrors = Partial<Record<ContactField, string>>

export const CONTACT_LIMITS = {
  nameMax: 100,
  messageMin: 10,
  messageMax: 2000,
}

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/

export function validateContact(input: Partial<ContactInput>): ContactErrors {
  const errors: ContactErrors = {}
  const name = String(input.name ?? '').trim()
  const email = String(input.email ?? '').trim()
  const message = String(input.message ?? '').trim()

  if (!name) errors.name = 'Please enter your name.'
  else if (name.length > CONTACT_LIMITS.nameMax) errors.name = `Please keep your name under ${CONTACT_LIMITS.nameMax} characters.`

  if (!email) errors.email = 'Please enter your email.'
  else if (!EMAIL_RE.test(email)) errors.email = 'This email doesn’t look right.'

  if (!message) errors.message = 'Please write a message.'
  else if (message.length < CONTACT_LIMITS.messageMin)
    errors.message = `Please write at least ${CONTACT_LIMITS.messageMin} characters.`
  else if (message.length > CONTACT_LIMITS.messageMax)
    errors.message = `Please keep it under ${CONTACT_LIMITS.messageMax} characters.`

  return errors
}
