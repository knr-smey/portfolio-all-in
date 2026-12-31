<script setup lang="ts">
import type { Question } from '~/data/tools/trade-learn/types'

const props = defineProps<{ questions: Question[] }>()
const { text } = useTradeLearn()

const chosen = ref<(number | null)[]>(props.questions.map(() => null))
const checked = ref(false)
const missing = ref(false)
const score = computed(() => props.questions.filter((q, i) => chosen.value[i] === q.answer).length)

function check() {
  missing.value = chosen.value.includes(null)
  checked.value = !missing.value
}

function again() {
  chosen.value = props.questions.map(() => null)
  checked.value = false
}
</script>

<template>
  <form class="quiz" aria-labelledby="quiz-title" @submit.prevent="check">
    <header>
      <h2 id="quiz-title">{{ text.quiz.title }}</h2>
      <p class="muted">{{ text.quiz.intro }}</p>
    </header>

    <fieldset v-for="(q, i) in questions" :key="q.question" class="card" :disabled="checked">
      <legend><span class="eyebrow">{{ text.quiz.question(i + 1) }}</span>{{ q.question }}</legend>
      <label v-for="(option, n) in q.options" :key="option" :class="{ 'is-right': checked && n === q.answer, 'is-wrong': checked && n === chosen[i] && n !== q.answer }">
        <input v-model="chosen[i]" type="radio" :name="`q${i}`" :value="n" />
        {{ option }}
      </label>
      <p v-if="checked" class="why">
        <strong>{{ chosen[i] === q.answer ? text.quiz.right : text.quiz.wrong(q.options[q.answer]) }}</strong> {{ q.why }}
      </p>
    </fieldset>

    <div class="end">
      <div role="status">
        <p v-if="missing" class="error">{{ text.quiz.missing }}</p>
        <p v-if="checked">
          <strong>{{ text.quiz.score(score, questions.length) }}</strong>
          {{ score === questions.length ? text.quiz.perfect : text.quiz.keepGoing }}
        </p>
      </div>
      <button v-if="checked" type="button" class="btn" @click="again">{{ text.quiz.again }}</button>
      <button v-else type="submit" class="btn btn--primary">{{ text.quiz.check }}</button>
    </div>
  </form>
</template>

<style scoped>
.quiz {
  display: grid;
  gap: 16px;
}

h2 {
  font-size: 1.4rem;
}

fieldset {
  display: grid;
  gap: 8px;
  min-width: 0;
  padding: 20px;
}

legend {
  float: left;
  display: grid;
  gap: 4px;
  padding: 0;
  font-weight: 700;
}

label {
  display: flex;
  align-items: center;
  gap: 12px;
  min-height: 46px;
  padding: 10px 14px;
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
}

label:has(input:checked) {
  border-color: var(--accent);
}

label.is-right {
  border-color: var(--success);
}

label.is-wrong {
  border-color: var(--danger);
}

input {
  flex-shrink: 0;
  width: 18px;
  height: 18px;
  margin: 0;
  accent-color: var(--accent);
}

.why {
  color: var(--muted);
  font-size: 0.95rem;
}

.why strong {
  color: var(--fg);
}

.end {
  display: grid;
  justify-items: start;
  gap: 12px;
}
</style>
