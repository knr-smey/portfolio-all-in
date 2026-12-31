// New Year curtain shown over the site when it opens (app/components/layout/NewYearCurtain.vue).
// It counts down to midnight on 1 January of `year`, in the visitor's own time zone.
export const newYear = {
  year: 2027,
  /** Local date and time after which the curtain no longer shows */
  showUntil: '2027-01-08T00:00:00',
  label: 'New Year countdown',
  eyebrow: 'Counting down to',
  units: {
    days: 'Days',
    hours: 'Hours',
    minutes: 'Minutes',
    seconds: 'Seconds',
  },
  enter: 'Enter site',
  hint: 'Or drag the curtain open',
  /** The nav button that brings the curtain back */
  reopen: 'Show New Year countdown',
  done: 'Happy New Year',
  doneNote: 'Thanks for stopping by. Wishing you a good year ahead.',
}

/** Remembers, for this browser tab, that the visitor opened the curtain */
export const curtainSeenKey = 'new-year-curtain-seen'

/** Runs before the first paint: an opened (or outdated) curtain must not flash on every refresh */
export const curtainInitScript = `try{if(sessionStorage.getItem('${curtainSeenKey}')==='1'||Date.now()>=new Date('${newYear.showUntil}').getTime())document.documentElement.dataset.curtain='seen'}catch(e){}`
