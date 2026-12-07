/**
 * Slides one highlight box under the selected option of a group.
 * The first placement, a group shown again after being hidden and a resize place it without sliding.
 */
export function createSelectionIndicator(group: HTMLElement, selected: () => HTMLElement | null | undefined) {
  const indicator = group.querySelector<HTMLElement>('.selection-indicator')!
  let placed = ''

  function place(instant: boolean) {
    const item = selected()
    if (!item || !item.offsetWidth) {
      placed = ''
      return
    }
    const { offsetLeft: x, offsetTop: y, offsetWidth: width, offsetHeight: height } = item
    const key = `${x}:${y}:${width}:${height}`
    if (key === placed) return
    // Nothing to slide from when the group was hidden or never placed.
    const jump = instant || !placed
    placed = key
    if (jump) indicator.dataset.instant = ''
    indicator.style.transform = `translate(${x}px, ${y}px)`
    indicator.style.width = `${width}px`
    indicator.style.height = `${height}px`
    indicator.dataset.placed = ''
    if (jump) requestAnimationFrame(() => requestAnimationFrame(() => delete indicator.dataset.instant))
  }

  new ResizeObserver(() => place(true)).observe(group)
  void document.fonts?.ready.then(() => place(true))
  place(true)

  return { update: () => place(false) }
}
