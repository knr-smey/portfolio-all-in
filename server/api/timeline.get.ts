import { about } from '../../app/data/about'

/** Experience and education for the home page. Shows the text in app/data/about.ts until you save in the dashboard. */
export default defineEventHandler(async (): Promise<Timelines> => {
  const start: Timelines = { experience: about.experience, education: about.education }
  try {
    return {
      experience: (await readContent<TimelineEntry[]>('experience')) ?? start.experience,
      education: (await readContent<TimelineEntry[]>('education')) ?? start.education,
    }
  } catch (err) {
    console.error('[timeline] could not read the database', err)
    return start
  }
})
