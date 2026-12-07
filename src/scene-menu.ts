import type { SceneEntry } from './scenes'

const sizeFormat = new Intl.NumberFormat('fr', { minimumFractionDigits: 1, maximumFractionDigits: 1 })

export function formatSceneSize(size: number | undefined) {
  return size === undefined ? '—' : `${sizeFormat.format(size / 1_000_000)} Mo`
}

interface SceneMenuOptions {
  root: HTMLElement
  button: HTMLButtonElement
  menu: HTMLElement
  openItem: HTMLButtonElement
  recents: HTMLElement
  onOpen(): void
  onOpenFile(): void
  onChoose(entry: SceneEntry): void
}

/** Menu button pattern: the scene badge opens a menu with the file action and the recent scenes. */
export function createSceneMenu({ root, button, menu, openItem, recents, onOpen, onOpenFile, onChoose }: SceneMenuOptions) {
  let entries: SceneEntry[] = []
  let activeId: string | undefined

  function items() {
    return Array.from(menu.querySelectorAll<HTMLButtonElement>('[role^="menuitem"]'))
  }

  function focusItem(index: number) {
    const list = items()
    list[(index + list.length) % list.length]?.focus()
  }

  function isOpen() {
    return !menu.hidden
  }

  function open(focus: 'first' | 'last' | 'checked' = 'checked') {
    if (button.disabled) return
    if (!isOpen()) {
      menu.hidden = false
      button.setAttribute('aria-expanded', 'true')
      onOpen()
    }
    const list = items()
    const checked = list.findIndex((item) => item.getAttribute('aria-checked') === 'true')
    focusItem(focus === 'last' ? list.length - 1 : focus === 'checked' && checked >= 0 ? checked : 0)
  }

  function close(returnFocus = false) {
    if (!isOpen()) return
    menu.hidden = true
    button.setAttribute('aria-expanded', 'false')
    if (returnFocus) button.focus()
  }

  function render(nextEntries: SceneEntry[], nextActiveId: string | undefined) {
    entries = nextEntries
    activeId = nextActiveId
    const focusedId = (document.activeElement as HTMLElement | null)?.dataset.sceneId
    recents.replaceChildren(...entries.map((entry) => {
      const item = document.createElement('button')
      item.type = 'button'
      item.className = 'menu-item scene-recent'
      item.setAttribute('role', 'menuitemradio')
      item.setAttribute('aria-checked', String(entry.id === activeId))
      item.tabIndex = -1
      item.dataset.sceneId = entry.id
      const check = document.createElement('span')
      check.className = 'menu-check'
      check.setAttribute('aria-hidden', 'true')
      const name = document.createElement('span')
      name.className = 'menu-label'
      name.textContent = entry.fileName
      const size = document.createElement('span')
      size.className = 'menu-meta'
      size.textContent = formatSceneSize(entry.size)
      item.append(check, name, size)
      return item
    }))
    if (focusedId) recents.querySelector<HTMLElement>(`[data-scene-id="${CSS.escape(focusedId)}"]`)?.focus()
  }

  button.addEventListener('click', () => (isOpen() ? close() : open()))
  button.addEventListener('keydown', (event) => {
    if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
      event.preventDefault()
      open(event.key === 'ArrowUp' ? 'last' : 'first')
    }
  })
  menu.addEventListener('keydown', (event) => {
    const list = items()
    const index = list.indexOf(document.activeElement as HTMLButtonElement)
    switch (event.key) {
      case 'ArrowDown': focusItem(index + 1); break
      case 'ArrowUp': focusItem(index - 1); break
      case 'Home': focusItem(0); break
      case 'End': focusItem(list.length - 1); break
      case 'Escape': close(true); break
      case 'Tab': close(); return
      default: return
    }
    event.preventDefault()
  })
  openItem.addEventListener('click', () => {
    close(true)
    onOpenFile()
  })
  recents.addEventListener('click', (event) => {
    const item = (event.target as Element).closest<HTMLElement>('[data-scene-id]')
    const entry = entries.find(({ id }) => id === item?.dataset.sceneId)
    if (!entry) return
    close(true)
    if (entry.id !== activeId) onChoose(entry)
  })
  document.addEventListener('pointerdown', (event) => {
    if (isOpen() && !root.contains(event.target as Node)) close()
  })

  return { render, close }
}
