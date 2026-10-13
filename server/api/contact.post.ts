import { Resend } from 'resend'

export default defineEventHandler(async (event) => {
  const body = await readBody<Partial<ContactInput>>(event)

  // Bots fill every field. Pretend it worked so they don't retry.
  if (body?.company) return { ok: true }

  const errors = validateContact(body ?? {})
  if (Object.keys(errors).length) {
    throw createError({ statusCode: 400, statusMessage: 'Please check the form.', data: { errors } })
  }

  const { resendApiKey, contactToEmail, contactFromEmail } = useRuntimeConfig(event)
  if (!resendApiKey || !contactToEmail) {
    console.error('[contact] RESEND_API_KEY or CONTACT_TO_EMAIL is not set')
    throw createError({ statusCode: 500, statusMessage: 'The contact form is not set up yet. Please email me directly.' })
  }

  const name = body!.name!.trim()
  const email = body!.email!.trim()
  const message = body!.message!.trim()

  const resend = new Resend(resendApiKey)
  const { error } = await resend.emails.send({
    from: contactFromEmail,
    to: contactToEmail,
    replyTo: email,
    subject: `New message from ${name}`,
    text: `Name: ${name}\nEmail: ${email}\n\n${message}`,
  })

  if (error) {
    console.error('[contact] Resend error', error)
    throw createError({ statusCode: 502, statusMessage: 'Sorry, the message could not be sent. Please try again later.' })
  }

  return { ok: true }
})
