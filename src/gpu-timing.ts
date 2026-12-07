const historyLength = 30
const commonRefreshRates = [60, 75, 90, 120, 144, 165, 240]
const precise = new Intl.NumberFormat('fr', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
const regular = new Intl.NumberFormat('fr', { minimumFractionDigits: 1, maximumFractionDigits: 1 })

export function formatMilliseconds(value: number) {
  return (value < 1 ? precise : regular).format(value)
}

/** Estimates the display refresh rate from the median interval between animation frames. */
export function estimateRefreshRate(samples = 30): Promise<number> {
  if (document.hidden) return Promise.resolve(60)
  return new Promise((resolve) => {
    const intervals: number[] = []
    let previous: number | undefined
    function step(time: number) {
      if (previous !== undefined) intervals.push(time - previous)
      previous = time
      if (intervals.length < samples) {
        requestAnimationFrame(step)
        return
      }
      intervals.sort((a, b) => a - b)
      const measured = 1000 / intervals[intervals.length >> 1]
      resolve(commonRefreshRates.reduce((best, rate) => (Math.abs(rate - measured) < Math.abs(best - measured) ? rate : best)))
    }
    requestAnimationFrame(step)
  })
}

interface TimingElements {
  panel: HTMLElement
  value: HTMLOutputElement
  budget: HTMLElement
  gauge: HTMLElement
  fill: HTMLElement
  stats: HTMLElement
}

/** « Temps de calcul GPU » panel: last duration, frame budget gauge and statistics of the current context. */
export function createGpuTimingPanel({ panel, value, budget, gauge, fill, stats }: TimingElements) {
  const history: number[] = []
  let budgetMs = 1000 / 60

  function showGauge(duration: number | undefined) {
    const share = duration === undefined ? 0 : Math.min(1, duration / budgetMs)
    fill.style.inlineSize = `${share * 100}%`
    gauge.setAttribute('aria-valuenow', String(Math.round(share * 100)))
  }

  function reset() {
    history.length = 0
    value.value = '—'
    stats.textContent = 'moy. — · max —'
    showGauge(undefined)
  }

  return {
    setAvailable(available: boolean) {
      panel.dataset.state = available ? 'live' : 'unavailable'
      reset()
      if (!available) value.value = 'Indisponible'
    },
    setRefreshRate(rate: number) {
      budgetMs = 1000 / rate
      budget.textContent = `/ ${regular.format(budgetMs)} ms · ${rate} Hz`
      showGauge(history.at(-1))
    },
    reset,
    pending() {
      if (!history.length) value.value = '…'
    },
    push(duration: number) {
      history.push(duration)
      if (history.length > historyLength) history.shift()
      const average = history.reduce((sum, sample) => sum + sample, 0) / history.length
      value.value = formatMilliseconds(duration)
      stats.textContent = `moy. ${formatMilliseconds(average)} · max ${formatMilliseconds(Math.max(...history))} ms`
      showGauge(duration)
    },
    fail() {
      value.value = 'Indisponible'
      showGauge(undefined)
    },
  }
}
