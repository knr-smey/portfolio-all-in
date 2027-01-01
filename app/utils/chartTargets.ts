// Intermediate guides only. The strategy's actual exit stays at its original target.
export function chartTargets(entry: number, target: number) {
  const prices = new Set([entry, target].map(value => value.toFixed(2)))
  return [0.5, 0.75].flatMap((fraction, index) => {
    const price = (entry + (target - entry) * fraction).toFixed(2)
    if (prices.has(price)) return []
    prices.add(price)
    return [{ name: 'TP' + (index + 1), price: Number(price) }]
  })
}
