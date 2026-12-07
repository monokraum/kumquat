import { WebGPURenderer } from 'three/webgpu'
import type { Scene } from 'three/webgpu'
import { FRAME } from './camera'
import type { LineOfSight } from './camera'
import { createGpuTimingPanel, estimateRefreshRate } from './gpu-timing'
import { createPipeline } from './pipeline'
import type { FrameRegion } from './pipeline'
import { projectionDensityGradient } from './projection-density'
import { isProjection } from './projection-layout'
import type { Projection } from './projection-layout'
import { createProjectionView } from './projection-view'
import { createSceneExplorer } from './scene-explorer'
import { createSceneMenu } from './scene-menu'
import { createSelectionIndicator } from './selection-indicator'
import { createRecentScenes, defaultScene, disposeScene, readScene } from './scenes'
import type { SceneEntry } from './scenes'
import './style.css'

function element<T extends HTMLElement>(id: string) {
  return document.getElementById(id) as T
}

const backend = element('backend')
const backendBadge = backend.parentElement!
const workspace = element('workspace')
const viewport = element('viewport')
const status = element('render-status')
const sceneName = element('scene-name')
const sceneButton = element<HTMLButtonElement>('scene-button')
const controls = element<HTMLFieldSetElement>('controls')
const file = element<HTMLInputElement>('scene-file')
const projection = element<HTMLSelectElement>('projection')
const projectionKind = element('projection-kind')
const yaw = element<HTMLInputElement>('yaw')
const pitch = element<HTMLInputElement>('pitch')
const roll = element<HTMLInputElement>('roll')
const baseline = element<HTMLInputElement>('baseline')
const stereoControls = element('stereo-controls')
const stereoPanel = element('stereo-panel')
const mapPanel = element('projection-panel')
const mapViewport = element('projection-preview')
const stereoCanvas = element('stereo-canvas')
const eyeFrames = [element('frame-left'), element('frame-right')] as const
const previewEyes = element<HTMLFieldSetElement>('projection-eyes')
const fovToggle = element<HTMLButtonElement>('projection-fov')
const densityToggle = element<HTMLButtonElement>('projection-density')
const densityLegend = element('projection-density-legend')
element('projection-density-ramp').style.backgroundImage = projectionDensityGradient
const scenePanel = element('scene-panel')
const sceneViewport = element('scene-viewport')
const sceneLos = element('scene-los')
const sceneReset = element<HTMLButtonElement>('scene-reset')
const tabs = Array.from(document.querySelectorAll<HTMLButtonElement>('#view-tabs [role=tab]'))
const fullscreen = element<HTMLButtonElement>('fullscreen')
const tabIndicator = createSelectionIndicator(element('view-tabs'), () => tabs.find((tab) => tab.getAttribute('aria-selected') === 'true'))
const eyeIndicator = createSelectionIndicator(previewEyes, () => previewEyes.querySelector('input:checked')?.closest('label'))
const projectionView = createProjectionView(
  mapViewport,
  element<HTMLCanvasElement>('projection-map'),
  element<HTMLCanvasElement>('projection-outline'),
  element('projection-status'),
)
const timing = createGpuTimingPanel({
  panel: element('gpu-timing'),
  value: element<HTMLOutputElement>('gpu-time'),
  budget: element('gpu-budget'),
  gauge: element('gpu-gauge'),
  fill: element('gpu-gauge-fill'),
  stats: element('gpu-stats'),
})
const recentScenes = createRecentScenes()
const sceneMenu = createSceneMenu({
  root: element('scene-menu-root'),
  button: sceneButton,
  menu: element('scene-menu'),
  openItem: element<HTMLButtonElement>('scene-open'),
  recents: element('scene-recents'),
  onOpen() {
    renderSceneMenu()
    void recentScenes.measureBuiltins().then(renderSceneMenu)
  },
  onOpenFile: () => file.click(),
  onChoose: (entry) => void load(entry),
})
type WorkspaceView = 'reprojected' | 'scene'
let view: WorkspaceView = 'reprojected'
let renderer: WebGPURenderer | undefined
let pipeline: ReturnType<typeof createPipeline> | undefined
let explorer: ReturnType<typeof createSceneExplorer> | undefined
let scene: Scene | undefined
let activeScene: SceneEntry | undefined
let loadVersion = 0
let scheduled = false
let timingAvailable = false
let warpSample: { scope: string; angles: string } | undefined
let timingPending = false
let timingQueued = false
let showDensity = false
let showFov = true

function message(text: string, error = false) {
  status.textContent = text
  status.dataset.error = String(error)
}

function errorMessage(error: unknown) {
  return error instanceof Error ? error.message : String(error)
}

function numberValue(control: HTMLInputElement, fallback: number) {
  const value = control.valueAsNumber
  return Number.isFinite(value) ? Math.min(Number(control.max), Math.max(Number(control.min), value)) : fallback
}

function renderSceneMenu() {
  sceneMenu.render(recentScenes.list(), activeScene?.id)
}

function showView(next: WorkspaceView) {
  if (next !== view) {
    endLosDrag()
    resetReprojectionTiming()
  }
  view = next
  document.body.dataset.view = view
  scenePanel.hidden = view !== 'scene'
  explorer?.setActive(view === 'scene')
  stereoPanel.hidden = view === 'scene'
  stereoControls.hidden = view === 'scene'
  mapPanel.hidden = view === 'scene'
  projection.disabled = view === 'scene'
  for (const tab of tabs) {
    const selected = tab.dataset.view === view
    tab.setAttribute('aria-selected', String(selected))
    tab.tabIndex = selected ? 0 : -1
  }
  tabIndicator.update()
  schedule()
}

function fitFrame(frame: HTMLElement, surface: DOMRect, scaleX: number, scaleY: number): FrameRegion {
  const rect = frame.getBoundingClientRect()
  const scale = Math.max(.001, Math.min(rect.width / FRAME.width, rect.height / FRAME.height))
  const width = FRAME.width * scale
  const height = FRAME.height * scale
  return [
    (rect.left - surface.left + (rect.width - width) / 2) * scaleX,
    (rect.top - surface.top + (rect.height - height) / 2) * scaleY,
    width * scaleX,
    height * scaleY,
  ]
}

const angleFormat = new Intl.NumberFormat('fr', { maximumFractionDigits: 1 })

function resetReprojectionTiming() {
  warpSample = undefined
  timingQueued = false
  if (timingAvailable) timing.reset()
}

function updateReprojectionTiming(mode: Projection, los: LineOfSight, revision: number) {
  if (!timingAvailable || !pipeline) return
  const scope = `${mode}:${revision}`
  const angles = `${los.yaw}:${los.pitch}:${los.roll}`
  if (warpSample?.scope !== scope) resetReprojectionTiming()
  if (warpSample?.angles === angles) return
  if (timingPending) {
    timingQueued = true
    return
  }

  const sample = { scope, angles }
  warpSample = sample
  timingPending = true
  timing.pending()
  void pipeline.measureReprojection(mode).then((milliseconds) => {
    if (warpSample !== sample) return
    if (milliseconds !== undefined && Number.isFinite(milliseconds) && milliseconds >= 0) timing.push(milliseconds)
    else timing.fail()
  }).catch((error: unknown) => {
    if (warpSample !== sample) return
    console.warn('Mesure GPU indisponible.', error)
    timing.fail()
  }).finally(() => {
    timingPending = false
    if (!timingQueued) return
    timingQueued = false
    schedule()
  })
}

function draw(activeScene: Scene) {
  if (!renderer || !pipeline || !explorer) return
  const host = view === 'scene' ? sceneViewport : stereoCanvas
  const surface = host.getBoundingClientRect()
  if (!surface.width || !surface.height) return

  if (renderer.domElement.parentElement !== host) host.prepend(renderer.domElement)
  const ratio = Math.min(window.devicePixelRatio, 2)
  const width = Math.max(1, Math.round(surface.width * ratio))
  const height = Math.max(1, Math.round(surface.height * ratio))
  if (renderer.domElement.width !== width || renderer.domElement.height !== height) {
    renderer.setSize(width, height, false)
  }

  const los = { yaw: numberValue(yaw, 0), pitch: numberValue(pitch, 0), roll: numberValue(roll, 0) }
  const gap = numberValue(baseline, 63)
  if (view === 'scene') {
    explorer.draw(activeScene, los, gap, width / height)
    sceneLos.textContent = [los.yaw, los.pitch, los.roll].map((value) => angleFormat.format(value) + '°').join(' · ')
    return
  }

  const mode = isProjection(projection.value) ? projection.value : 'cubemap'
  const scaleX = width / surface.width
  const scaleY = height / surface.height
  const revision = pipeline.draw(activeScene, {
    frames: [fitFrame(eyeFrames[0], surface, scaleX, scaleY), fitFrame(eyeFrames[1], surface, scaleX, scaleY)],
    projection: mode,
    los,
    baseline: gap,
  })
  const eye = previewEyes.querySelector<HTMLInputElement>('input:checked')?.value === 'right' ? 1 : 0
  projectionKind.textContent = projection.selectedOptions[0].text
  projectionView.update({ projection: mode, eye, revision, los, showFov, showDensity }, pipeline.readProjection)
  updateReprojectionTiming(mode, los, revision)
}

function schedule() {
  if (!scene || scheduled) return
  scheduled = true
  requestAnimationFrame(() => {
    scheduled = false
    if (!scene) return
    try {
      draw(scene)
    } catch (error) {
      console.error(error)
      message(`Erreur de rendu. ${errorMessage(error)}`, true)
    }
  })
}

async function load(entry: SceneEntry) {
  const version = ++loadVersion
  message(`Chargement de ${entry.fileName}…`)
  let next: Scene | undefined
  try {
    next = await readScene(await entry.read())
    if (version !== loadVersion) return
    draw(next)
    if (scene) disposeScene(scene)
    scene = next
    explorer?.setScene(scene)
    next = undefined
    activeScene = entry
    recentScenes.touch(entry)
    renderSceneMenu()
    sceneName.textContent = entry.fileName
    sceneName.title = entry.fileName
    viewport.dataset.ready = 'true'
    previewEyes.disabled = showDensity
    densityToggle.disabled = false
    sceneReset.disabled = false
    message('')
  } catch (error) {
    if (version === loadVersion) {
      const stage = next ? 'Rendu de la scène impossible.' : 'Chargement du GLB impossible.'
      message(`${stage} ${errorMessage(error)}`, true)
      if (!scene) projectionView.reset()
      schedule()
    }
  } finally {
    if (next) disposeScene(next)
  }
}

function openFile(selected: File | undefined) {
  if (selected) void load(recentScenes.fromFile(selected))
}

file.addEventListener('change', () => {
  openFile(file.files?.[0])
  file.value = ''
})
projection.addEventListener('change', schedule)
previewEyes.addEventListener('change', () => {
  eyeIndicator.update()
  schedule()
})
fovToggle.addEventListener('click', () => {
  showFov = !showFov
  fovToggle.setAttribute('aria-pressed', String(showFov))
  schedule()
})
densityToggle.addEventListener('click', () => {
  showDensity = !showDensity
  densityToggle.setAttribute('aria-pressed', String(showDensity))
  densityLegend.hidden = !showDensity
  previewEyes.disabled = showDensity
  schedule()
})
sceneReset.addEventListener('click', () => explorer?.reset())

for (const [index, tab] of tabs.entries()) {
  tab.addEventListener('click', () => showView(tab.dataset.view as WorkspaceView))
  tab.addEventListener('keydown', (event) => {
    const destination = event.key === 'ArrowRight' ? (index + 1) % tabs.length
      : event.key === 'ArrowLeft' ? (index + tabs.length - 1) % tabs.length
      : event.key === 'Home' ? 0 : event.key === 'End' ? tabs.length - 1 : undefined
    if (destination === undefined) return
    event.preventDefault()
    tabs[destination].focus()
    showView(tabs[destination].dataset.view as WorkspaceView)
  })
}

fullscreen.hidden = !document.fullscreenEnabled
fullscreen.addEventListener('click', async () => {
  try {
    if (document.fullscreenElement) await document.exitFullscreen()
    else await document.documentElement.requestFullscreen()
  } catch (error) {
    message(`Plein écran indisponible. ${errorMessage(error)}`, true)
  }
})
document.addEventListener('fullscreenchange', () => {
  const active = Boolean(document.fullscreenElement)
  const label = active ? 'Quitter le plein écran' : 'Plein écran'
  fullscreen.setAttribute('aria-pressed', String(active))
  fullscreen.setAttribute('aria-label', label)
  fullscreen.title = label
  schedule()
})

const resize = new ResizeObserver(schedule)
for (const element of [stereoCanvas, sceneViewport, ...eyeFrames]) resize.observe(element)
;[yaw, pitch, roll, baseline].forEach((control) => {
  control.addEventListener('input', schedule)
  control.addEventListener('change', () => {
    control.value = String(numberValue(control, control === baseline ? 63 : 0))
    schedule()
  })
})
element('reset').addEventListener('click', () => {
  yaw.value = '0'
  pitch.value = '0'
  roll.value = '0'
  schedule()
})

workspace.addEventListener('dragover', (event) => {
  if (!sceneButton.disabled && event.dataTransfer?.types.includes('Files')) event.preventDefault()
})
workspace.addEventListener('drop', (event) => {
  if (sceneButton.disabled) return
  event.preventDefault()
  openFile(event.dataTransfer?.files[0])
})

interface LosDrag {
  surface: HTMLElement
  id: number
  x: number
  y: number
  yaw: number
  pitch: number
  degreesPerPixel: number
}

let drag: LosDrag | undefined

function endLosDrag() {
  if (!drag) return
  const { surface, id } = drag
  drag = undefined
  if (surface.hasPointerCapture(id)) surface.releasePointerCapture(id)
}

function enableLosDrag(surface: HTMLElement, dragScale: (event: PointerEvent) => number | undefined) {
  surface.addEventListener('pointerdown', (event) => {
    if (!scene || !pipeline || event.button !== 0 || drag) return
    const degreesPerPixel = dragScale(event)
    if (degreesPerPixel === undefined) return
    drag = {
      surface,
      id: event.pointerId,
      x: event.clientX,
      y: event.clientY,
      yaw: numberValue(yaw, 0),
      pitch: numberValue(pitch, 0),
      degreesPerPixel,
    }
    surface.setPointerCapture(event.pointerId)
  })
  surface.addEventListener('pointermove', (event) => {
    if (drag?.surface !== surface || event.pointerId !== drag.id) return
    const heading = drag.yaw + (event.clientX - drag.x) * drag.degreesPerPixel
    const elevation = drag.pitch - (event.clientY - drag.y) * drag.degreesPerPixel
    yaw.value = ((((heading + 180) % 360) + 360) % 360 - 180).toFixed(1)
    pitch.value = Math.max(-90, Math.min(90, elevation)).toFixed(1)
    schedule()
  })
  surface.addEventListener('lostpointercapture', (event) => {
    if (drag?.surface === surface && event.pointerId === drag.id) drag = undefined
  })
}

enableLosDrag(viewport, (event) => {
  if (event.target instanceof Element && event.target.closest('.eye-frame')) return 0.25
})
enableLosDrag(mapViewport, () => {
  if (view !== 'reprojected' || mapViewport.dataset.state !== 'ready') return
  const width = mapViewport.getBoundingClientRect().width
  if (width > 0) return 360 / width
})

async function initializeRenderer() {
  if (!window.isSecureContext) {
    throw new Error('WebGPU requiert un contexte sécurisé. Ouvrez app/index.html depuis le dossier décompressé ou utilisez l’adresse affichée par le lanceur Node.js.')
  }
  if (!navigator.gpu) {
    throw new Error('Le navigateur n’expose pas l’API WebGPU. Vérifiez l’accélération graphique dans chrome://gpu ou edge://gpu.')
  }
  const adapter = await navigator.gpu.requestAdapter()
  if (!adapter) {
    throw new Error('Le navigateur ne fournit aucun adaptateur WebGPU. Consultez « Problems Detected » dans chrome://gpu ou edge://gpu. Le GLB sera chargé après l’initialisation du rendu.')
  }

  let device: GPUDevice
  try {
    const requiredFeatures: GPUFeatureName[] = adapter.features.has('timestamp-query') ? ['timestamp-query'] : []
    device = await adapter.requestDevice({ requiredFeatures })
  } catch (error) {
    throw new Error(`Adaptateur WebGPU trouvé. La création du périphérique a échoué. ${errorMessage(error)}`)
  }

  const renderer = new WebGPURenderer({ antialias: false, device })
  try {
    await renderer.init()
  } catch (error) {
    device.destroy()
    throw new Error(`Périphérique WebGPU créé. L’initialisation du rendu Three.js a échoué. ${errorMessage(error)}`)
  }
  if (!('isWebGPUBackend' in renderer.backend) || renderer.backend.isWebGPUBackend !== true) {
    renderer.dispose()
    device.destroy()
    throw new Error('Three.js a basculé vers WebGL 2 pendant l’initialisation du rendu.')
  }
  return { renderer, software: adapter.info?.isFallbackAdapter === true, timestamps: device.features.has('timestamp-query') }
}

function setBackend(state: 'ready' | 'error', text: string) {
  backend.textContent = text
  backendBadge.dataset.state = state
}

async function start() {
  const { renderer: gpu, software, timestamps } = await initializeRenderer()
  renderer = gpu
  timingAvailable = timestamps
  timing.setAvailable(timestamps)
  if (timestamps) void estimateRefreshRate().then(timing.setRefreshRate)
  const onDeviceLost = gpu.onDeviceLost.bind(gpu)
  gpu.onDeviceLost = (info) => {
    onDeviceLost(info)
    endLosDrag()
    loadVersion++
    renderer = undefined
    pipeline = undefined
    sceneMenu.close()
    sceneButton.disabled = true
    controls.disabled = true
    previewEyes.disabled = true
    resetReprojectionTiming()
    timingAvailable = false
    timing.setAvailable(false)
    densityToggle.disabled = true
    densityLegend.hidden = true
    sceneReset.disabled = true
    explorer?.setActive(false)
    projectionView.reset()
    viewport.dataset.ready = 'false'
    setBackend('error', 'interrompu')
    message('Le périphérique WebGPU a été perdu. Rechargez la page pour relancer le rendu.', true)
  }
  pipeline = createPipeline(gpu)
  explorer = createSceneExplorer(gpu, sceneViewport, schedule)
  explorer.setActive(view === 'scene')
  gpu.domElement.setAttribute('aria-hidden', 'true')
  setBackend('ready', software ? 'logiciel' : 'actif')
  sceneButton.disabled = false
  controls.disabled = false
  renderSceneMenu()
  if (defaultScene) await load(defaultScene)
  else message('Choisissez un fichier GLB pour afficher une scène.')
}

void start().catch((error) => {
  setBackend('error', 'indisponible')
  timing.setAvailable(false)
  projectionView.reset()
  message(errorMessage(error), true)
})
