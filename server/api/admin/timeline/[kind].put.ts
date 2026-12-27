/** Saves the whole experience or education list, in the order it was sent. */
export default defineAdminHandler(async (event) => {
  const kind = TIMELINE_KINDS.find((k) => k === getRouterParam(event, 'kind'))
  if (!kind) throw createError({ statusCode: 404, statusMessage: 'Unknown list' })

  const { entries, errors } = validateTimeline(await readBody(event))
  if (Object.keys(errors).length) {
    throw createError({ statusCode: 400, statusMessage: 'Please check the marked fields.', data: { errors } })
  }

  await writeContent(kind, entries)
  return { entries }
})
