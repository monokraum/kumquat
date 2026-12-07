import { AmbientLight, Color, DirectionalLight, LoadingManager, Mesh, Scene, Texture } from 'three/webgpu'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'

const referenceFiles = import.meta.glob<string>('../references/*.glb', {
  eager: true, import: 'default', query: '?url',
})

export interface SceneEntry {
  id: string
  fileName: string
  /** Size in bytes, unknown for a built-in scene until it has been read. */
  size?: number
  read(): Promise<ArrayBuffer>
}

function builtinEntry(path: string, url: string): SceneEntry {
  const fileName = path.slice(path.lastIndexOf('/') + 1)
  let bytes: Promise<ArrayBuffer> | undefined
  const entry: SceneEntry = {
    id: `builtin:${fileName}`,
    fileName,
    read() {
      // Built-in scenes are data URLs in the offline package. Keep the bytes once read.
      bytes ??= fetch(url).then((response) => {
        if (!response.ok) throw new Error('Le GLB de référence est indisponible.')
        return response.arrayBuffer()
      }).then((buffer) => {
        entry.size = buffer.byteLength
        return buffer
      }).catch((error: unknown) => {
        bytes = undefined
        throw error
      })
      return bytes
    },
  }
  return entry
}

const builtinScenes = Object.entries(referenceFiles).map(([path, url]) => builtinEntry(path, url))
export const defaultScene = builtinScenes.find(({ fileName }) => fileName === 'reference-scene.glb') ?? builtinScenes[0]

/** Scenes listed under « Récents »: opened scenes first, then the built-in scenes never opened. */
export function createRecentScenes() {
  const opened: SceneEntry[] = []
  const imported = new Map<File, SceneEntry>()
  let fileCount = 0

  return {
    list() {
      return [...opened, ...builtinScenes.filter((entry) => !opened.includes(entry))]
    },
    fromFile(file: File) {
      let entry = imported.get(file)
      if (!entry) {
        entry = { id: `file:${++fileCount}`, fileName: file.name, size: file.size, read: () => file.arrayBuffer() }
        imported.set(file, entry)
      }
      return entry
    },
    /** Moves a successfully loaded scene to the top of the list. */
    touch(entry: SceneEntry) {
      const index = opened.indexOf(entry)
      if (index >= 0) opened.splice(index, 1)
      opened.unshift(entry)
    },
    /** Reads the built-in scenes whose size is still unknown. */
    async measureBuiltins() {
      await Promise.allSettled(builtinScenes.filter(({ size }) => size === undefined).map((entry) => entry.read()))
    },
  }
}

export async function readScene(bytes: ArrayBuffer) {
  if (bytes.byteLength < 12 || new DataView(bytes).getUint32(0, true) !== 0x46546c67) {
    throw new Error('Le fichier doit être au format .glb.')
  }

  const manager = new LoadingManager()
  manager.setURLModifier((url) => {
    if (url.startsWith('blob:') || url.startsWith('data:')) return url
    throw new Error('Le GLB doit contenir ses ressources pour être chargé hors ligne.')
  })

  const gltf = await new GLTFLoader(manager).parseAsync(bytes, '')
  const scene = new Scene()
  scene.background = new Color('#172332')
  scene.add(gltf.scene)
  if (!gltf.scene.getObjectByProperty('isLight', true)) {
    const key = new DirectionalLight(0xffffff, 2)
    key.position.set(3, 5, 4)
    scene.add(new AmbientLight(0xffffff, 1), key)
  }
  return scene
}

export function disposeScene(scene: Scene) {
  const materials = new Set<import('three/webgpu').Material>()
  const textures = new Set<Texture>()
  scene.traverse((object) => {
    if (!(object instanceof Mesh)) return
    object.geometry.dispose()
    const meshMaterials = Array.isArray(object.material) ? object.material : [object.material]
    meshMaterials.forEach((material) => materials.add(material))
  })
  materials.forEach((material) => {
    for (const value of Object.values(material)) {
      if (value instanceof Texture) textures.add(value)
    }
    material.dispose()
  })
  textures.forEach((texture) => {
    texture.dispose()
    if (texture.image instanceof ImageBitmap) texture.image.close()
  })
}
