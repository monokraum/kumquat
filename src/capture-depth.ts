import { Mesh, Triangle, Vector3 } from 'three/webgpu'
import type { Object3D } from 'three/webgpu'

/** Largest offset of an eye from the origin: half of the 200 mm maximum baseline. */
const EYE_REACH = 0.1
export const CAPTURE_FAR = 10_000
const MIN_NEAR = 0.01
const MAX_NEAR = 1_000

/** Distance from the origin to the closest triangle of the visible meshes, in world units. */
export function closestGeometryDistance(root: Object3D) {
  root.updateMatrixWorld(true)
  const origin = new Vector3()
  const triangle = new Triangle()
  const closest = new Vector3()
  let best = Infinity

  root.traverseVisible((object) => {
    if (!(object instanceof Mesh)) return
    const position = object.geometry.getAttribute('position')
    if (!position) return
    object.geometry.computeBoundingSphere()
    const sphere = object.geometry.boundingSphere!.clone().applyMatrix4(object.matrixWorld)
    if (sphere.distanceToPoint(origin) >= best) return

    // World-space positions once, then every triangle against the origin.
    const world = new Float32Array(position.count * 3)
    const vertex = new Vector3()
    for (let i = 0; i < position.count; i++) {
      vertex.fromBufferAttribute(position, i).applyMatrix4(object.matrixWorld)
      world[i * 3] = vertex.x
      world[i * 3 + 1] = vertex.y
      world[i * 3 + 2] = vertex.z
    }
    const index = object.geometry.getIndex()
    const count = index ? index.count : position.count
    const at = (i: number) => (index ? index.getX(i) : i) * 3
    for (let i = 0; i + 2 < count; i += 3) {
      const a = at(i), b = at(i + 1), c = at(i + 2)
      triangle.a.set(world[a], world[a + 1], world[a + 2])
      triangle.b.set(world[b], world[b + 1], world[b + 2])
      triangle.c.set(world[c], world[c + 1], world[c + 2])
      const distance = triangle.closestPointToPoint(origin, closest).length()
      if (distance < best) best = distance
    }
  })
  return best
}

/**
 * Near plane of the projection capture: half of the clearance left between the eyes and the
 * closest geometry, so that no surface is cut and distant relief keeps its depth resolution.
 */
export function captureNear(root: Object3D) {
  const clearance = closestGeometryDistance(root) - EYE_REACH
  if (!Number.isFinite(clearance)) return MIN_NEAR
  return Math.min(MAX_NEAR, Math.max(MIN_NEAR, clearance / 2))
}
