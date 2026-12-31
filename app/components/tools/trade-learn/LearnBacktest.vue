<script setup lang="ts">
import type { LearnMarket } from '~/data/tools/trade-learn/markets'
import type { Backtest } from '~/types/tradeLearn'

const props = defineProps<{ backtest: Backtest; market: LearnMarket }>()
const { text: all } = useTradeLearn()
const text = all.results.backtest

const percent = (value: number) => `${formatSigned(value, 1)}%`
const from = computed(() => formatDate(props.backtest.summary.from))
const to = computed(() => formatDate(props.backtest.summary.to))
const verdict = computed(() => {
  const { returnPct, holdReturnPct } = props.backtest.summary
  return returnPct < 0 ? text.verdictLoss : returnPct < holdReturnPct ? text.verdictBehind : text.verdictAhead
})
const notes = computed(() => [
  all.results.costs(props.backtest.costs.feePercent, props.backtest.costs.slippagePercent),
  ...(props.backtest.missingCandles ? [text.missing(props.backtest.missingCandles)] : []),
  ...(props.backtest.openTrade ? [text.openTrade] : []),
])
</script>

<template>
  <LearnPanel :title="text.title" :label="text.label" :intro="text.intro(from, to, formatNumber(backtest.candles, 0))">
    <p class="verdict">
      {{ text.verdict(backtest.summary.years, percent(backtest.summary.returnPct), percent(backtest.summary.holdReturnPct)) }}
      <strong>{{ verdict }}</strong>
    </p>
    <LearnStats :summary="backtest.summary" />
    <LearnCurve :curve="backtest.curve" />
    <LearnTable :title="all.results.yearly.title" :columns="all.results.yearly.columns">
      <tr v-for="row in backtest.yearly" :key="row.year">
        <td>{{ row.year }}</td>
        <td :class="gainClass(row.returnPct)">{{ percent(row.returnPct) }}</td>
        <td :class="gainClass(row.holdPct)">{{ percent(row.holdPct) }}</td>
      </tr>
    </LearnTable>
    <p class="muted small">{{ all.results.yearly.note(from, to) }}</p>
    <div class="last3">
      <h3>{{ text.last3 }}</h3>
      <LearnStats :summary="backtest.last3Years" />
    </div>
    <LearnTrades :title="all.results.list.title" :trades="backtest.trades" :decimals="market.priceDecimals" />
    <p class="muted small">
      {{ notes.join(' ') }} {{ text.past }}
      <template v-if="market.dataSource">
        {{ all.results.data }}
        <a :href="market.dataSource.creditUrl" target="_blank" rel="noopener noreferrer">{{ market.dataSource.credit }}</a>
        (<a :href="market.dataSource.licenceUrl" target="_blank" rel="noopener noreferrer">{{ market.dataSource.licence }}</a>).
      </template>
    </p>
  </LearnPanel>
</template>

<style scoped>
.verdict {
  padding-left: 16px;
  border-left: 3px solid var(--warm);
}

.last3 {
  display: grid;
  gap: 16px;
}

h3 {
  font-size: 1rem;
}

.small {
  font-size: 0.85rem;
}
</style>
