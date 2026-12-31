<script setup lang="ts">
definePageMeta({ layout: 'learn' })
const { text: all, lessons } = useTradeLearn()
const text = all.lessons

const index = lessons.findIndex((l) => l.slug === useRoute().params.slug)
const lesson = lessons[index]!
if (!lesson) throw createError({ statusCode: 404, statusMessage: 'Lesson not found', fatal: true })
const next = lessons[index + 1]

useLearnSeo(lesson.title, lesson.summary)
</script>

<template>
  <article class="lesson">
    <NuxtLink to="/tools/trade-learn/lessons" class="back-link">← {{ text.all }}</NuxtLink>
    <LearnHead :title="lesson.title" :intro="lesson.summary" />
    <LearnFigure v-if="lesson.figure" :figure="lesson.figure" />

    <section v-for="section in lesson.sections" :key="section.title" class="part">
      <h2>{{ section.title }}</h2>
      <p>{{ section.body }}</p>
      <ul v-if="section.points">
        <li v-for="point in section.points" :key="point">{{ point }}</li>
      </ul>
    </section>

    <section class="card remember">
      <h2>{{ text.remember }}</h2>
      <ul>
        <li v-for="line in lesson.remember" :key="line">{{ line }}</li>
      </ul>
    </section>

    <LearnQuiz :questions="lesson.quiz" />

    <NuxtLink v-if="next" :to="`/tools/trade-learn/lessons/${next.slug}`" class="btn next">{{ text.next }}: {{ next.title }} →</NuxtLink>
  </article>
</template>

<style scoped>
.lesson {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 36px;
  max-width: 720px;
}

.lesson > header {
  margin-bottom: 0;
}

.part,
.remember {
  display: grid;
  gap: 10px;
}

h2 {
  font-size: 1.15rem;
}

ul {
  display: grid;
  gap: 6px;
  padding-left: 20px;
}

.remember {
  padding: 24px;
}

.next {
  justify-self: start;
}
</style>
