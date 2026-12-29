// Snapshot the shipped content for new databases. Existing entries are never overwritten.
import { createJiti } from 'jiti'
import { writeFileSync } from 'node:fs'
const load = createJiti(import.meta.url)
const data = name => load('../app/data/' + name + '.ts')
const { profile: p } = data('profile')
const { about: a } = data('about')
const { site, sections, caseStudyText, contactFormText, errorText } = data('site')
const { posts, sharePageText, postTypes } = data('share')
const rows = []
function add(kind, slug, data, media = {}) {
  rows.push({ kind, slug, data, media })
}
function labels(source, prefix = '') {
  const out = {}
  for (const [key,value] of Object.entries(source)) {
    if (typeof value === 'string') out[prefix + key] = value
    else if (value && typeof value === 'object' && !Array.isArray(value))
      Object.assign(out, labels(value, prefix + key + '/'))
  }
  return out
}
add('profile','main',{
  availability:p.availability, headline:p.headline.main, soft:p.headline.soft, intro:p.heroIntro,
  primary:p.ctaWork, primaryLink:'/#work', secondary:p.ctaTools, secondaryLink:'/tools',
  stats:p.stats.map(({label})=>({label,value:null})), name:p.name, role:p.role,
  email:p.email, socials:p.socials, bio:a.bio, cvLabel:a.cvLabel,
}, {portrait:[{url:p.photo.src, alt:p.photo.alt}]})
const { url, logo, ...settings } = site
settings.nav = site.nav.map(link=>({hideOnSmall:false,...link}))
add('site','main',{...settings, footer:site.name}, {
  favicon:[{url:'/favicon.svg'}], 'touch-icon':[{url:'/apple-touch-icon.png'}], 'social-card':[{url:'/og-image.png'}],
})
add('page','home',labels({sections,contactFormText,about:Object.fromEntries(['title','eyebrow','techTitle','skillsTitle','experienceTitle','educationTitle'].map(k=>[k,a[k]]))}))
add('page','work',labels(caseStudyText))
add('page','share',labels({sharePageText,postTypes}))
add('page','tools',labels(data('tools/page').toolsPageText))
add('page','errors',labels(errorText))
a.skills.forEach((group,i)=>add('skill_group','group-'+(i+1),group))
data('techStack').techStack.forEach((tech,i)=>add('technology','tech-'+(i+1),{name:tech.name,icon:tech.name}))
for(const {slug,cover,coverPosition,caseStudy,...fields} of data('projects').projects){
  const {gallery,...study}=caseStudy
  add('project',slug,{url:'',repo:'',...fields,caseStudy:study},{
    cover:[{url:cover,alt:fields.title,crop:coverPosition || 'left top'}],
    gallery:gallery.map((url,i)=>({url,alt:fields.title+' screen '+(i+2)})),
  })
}
for(const {slug,sections,...fields} of posts)
  add('post',slug,{...fields,sections:sections.map((s,i)=>({id:'part-'+(i+1),points:[],links:[],...s}))})
for(const {slug,...tool} of data('tools/index').tools){
  const module = {removebg:'removeBg',video:'video',subtitle:'subtitle',chart:'chart'}[tool.icon]
  add('tool',slug,{...tool,labels:labels(data('tools/'+module)[module+'Text'])})
}
writeFileSync('backend-laravel/database/seeders/content-v1.json', JSON.stringify(rows,null,2)+'\n')
