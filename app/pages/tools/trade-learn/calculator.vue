<script setup lang="ts">
definePageMeta({ layout: 'learn' })
const { text } = useTradeLearn()
useLearnSeo(text.calculator.title, text.calculator.intro)
</script>

<template>
  <div>
    <LearnHead :title="text.calculator.title" :intro="text.calculator.intro" />
    <LearnCalculator />
  </div>
</template>
