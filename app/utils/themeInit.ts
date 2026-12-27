/** Where the visitor's choice is kept in localStorage */
export const THEME_KEY = 'theme'

/** Runs in <head> before the page paints. Keep it tiny and dependency-free. */
export const themeInitScript = `try{var t=localStorage.getItem('${THEME_KEY}');if(t!=='light'&&t!=='dark'){t=matchMedia('(prefers-color-scheme: light)').matches?'light':'dark'}document.documentElement.dataset.theme=t}catch(e){document.documentElement.dataset.theme='dark'}`
