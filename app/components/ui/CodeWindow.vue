<script setup lang="ts">
import type { CodeToken } from '~/data/site'

defineProps<{
  file: string
  lines: CodeToken[][]
  command: string
  output: string
}>()
</script>

<template>
  <div class="card window">
    <p class="file">{{ file }}</p>
    <ol class="code">
      <li v-for="(line, i) in lines" :key="i">
        <code><span v-for="(token, j) in line" :key="j" :class="token[0]">{{ token[1] }}</span></code>
      </li>
    </ol>
    <div class="terminal">
      <p><span class="comment">$</span> {{ command }}</p>
      <p class="output">{{ output }}</p>
    </div>
  </div>
</template>

<style scoped>
.window {
  width: 100%;
  overflow: hidden;
  font-family: var(--font-mono);
  font-size: clamp(0.75rem, 2vw, 0.9rem);
  line-height: 1.75;
}

.file {
  padding: 10px 20px;
  border-bottom: 1px solid var(--line);
  color: var(--muted);
}

.code {
  padding: 16px 20px 16px 0;
  list-style: none;
  counter-reset: line;
}

.code li {
  display: grid;
  grid-template-columns: 48px minmax(0, 1fr);
  counter-increment: line;
}

.code li::before {
  content: counter(line);
  padding-right: 16px;
  color: var(--muted);
  text-align: right;
  user-select: none;
}

/* Long addresses wrap instead of making the page scroll sideways */
code {
  font: inherit;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}

.keyword {
  color: var(--accent);
}

.type,
.number {
  color: var(--warm);
}

.string {
  color: var(--success);
}

.comment {
  color: var(--muted);
}

.terminal {
  padding: 14px 20px;
  border-top: 1px solid var(--line);
  background: var(--surface-2);
}

.output {
  color: var(--danger);
}
</style>
