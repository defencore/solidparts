import * as THREE from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js'
import { OBJLoader } from 'three/addons/loaders/OBJLoader.js'
import { gunzipSync, strFromU8 } from 'fflate'
import { driveMotion } from './drive'
import type { Result } from './model'

function readModel(bytes: ArrayBuffer, circular: boolean) {
  const text = strFromU8(gunzipSync(new Uint8Array(bytes)))
  const split = text.indexOf('\n')
  const colors = JSON.parse(text.slice(0,split))
  const group = new OBJLoader().parse(text.slice(split+1))
  group.traverse(node => {
    if (!(node instanceof THREE.Mesh)) return
    const name = node.material.name
    const [r,g,b] = colors[name] || [.68,.72,.78]
    const matte = ['O_ring','Sealing_lip','Shoulder_washer','Steel_case'].includes(name)
    node.material.dispose()
    node.material = new THREE.MeshStandardMaterial({
      color:new THREE.Color().setRGB(r,g,b,THREE.SRGBColorSpace),
      metalness:matte ? 0 : .83, roughness:matte ? .58 : node.name.startsWith('Ball ') ? .18 : .31,
      side: THREE.DoubleSide,
    })
  })
  const bounds = new THREE.Box3().setFromObject(group, true)
  const center = bounds.getCenter(new THREE.Vector3())
  // A circular wheel only reaches the sides of its box. Fit its actual vertices
  // instead of reserving screen space for the box's empty corners.
  let radius = bounds.getBoundingSphere(new THREE.Sphere()).radius
  if (circular) {
    const point = new THREE.Vector3()
    let maxSq = 0
    for (const child of group.children) {
      if (!(child instanceof THREE.Mesh)) continue
      const vertices = child.geometry.getAttribute('position')
      for (let i = 0; i < vertices.count; i++) {
        maxSq = Math.max(maxSq, point.fromBufferAttribute(vertices, i).distanceToSquared(center))
      }
    }
    if (maxSq > 0) radius = Math.sqrt(maxSq)
  }
  const scale = 1 / radius
  group.scale.setScalar(scale)
  group.position.copy(center).multiplyScalar(-scale)
  return group
}

function dispose(model: THREE.Group) {
  model.traverse(node => {
    if (node instanceof THREE.Mesh) {
      node.geometry.dispose()
      node.material.dispose()
    }
  })
}

function motionFor(model: THREE.Group, {item, variant}: Result) {
  if (item.group !== 'motion/gear-drives') return
  const motions = driveMotion(item.id, variant)
  const axes = model.children.map(mesh => {
    // Repeated planets carry their occurrence number in parentheses.
    const motion = motions[mesh.name.split(' (')[0]]
    if (!(mesh instanceof THREE.Mesh) || !motion || !Number.isFinite(motion.spin)) return
    // The OBJ stores vertices in assembly space. Each gear rotates about its own
    // shaft, except the bevel wheels whose two axes intersect at the origin.
    const center = new THREE.Vector3()
    if (item.id !== 'miter-gear-pair') {
      mesh.geometry.computeBoundingBox()
      mesh.geometry.boundingBox!.getCenter(center)
      center.z = 0
    }
    const shift = new THREE.Vector3()
    const z = new THREE.Vector3(0,0,1)
    return (angle: number) => {
      mesh.rotation[motion.axis || 'z'] = motion.spin * angle
      shift.copy(center).applyQuaternion(mesh.quaternion)
      mesh.position.copy(center).applyAxisAngle(z, (motion.orbit || 0) * angle).sub(shift)
      mesh.position.x += (motion.slide || 0) * angle
    }
  })
  if (axes.length && axes.every(Boolean)) return (angle: number) => axes.forEach(move => move!(angle))
}

export function createScene(canvas: HTMLCanvasElement) {
  const renderer = new THREE.WebGLRenderer({canvas, alpha:true, antialias:true})
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2))
  const scene = new THREE.Scene()
  const pmrem = new THREE.PMREMGenerator(renderer)
  const room = new RoomEnvironment()
  const lighting = pmrem.fromScene(room, .025)
  scene.environment = lighting.texture
  room.dispose()
  pmrem.dispose()
  scene.environmentIntensity = 1.65
  const key = new THREE.DirectionalLight(0xf8fbff, 1.65)
  key.position.set(4,-3,8)
  const rim = new THREE.DirectionalLight(0xdcedff, 1.4)
  rim.position.set(-3,5,-2)
  const pivot = new THREE.Group()
  scene.add(key, rim, pivot)
  const camera = new THREE.OrthographicCamera(-1,1,1,-1,.01,20)
  camera.up.set(0,0,1)
  camera.position.set(2,-5,3.8)
  const controls = new OrbitControls(camera,canvas)
  controls.minZoom = .5
  controls.maxZoom = 7
  controls.enablePan = false
  controls.zoomSpeed = 1.2
  controls.rotateSpeed = .85
  controls.saveState()
  const render = () => renderer.render(scene, camera)
  const observer = new ResizeObserver(() => {
    const {clientWidth:w, clientHeight:h} = canvas
    if (!h || !w) return
    renderer.setSize(w,h,false)
    const dx = Math.max(1,w/h) * 1.16
    const dy = Math.max(1,h/w) * 1.16
    Object.assign(camera,{left:-dx,right:dx,top:dy,bottom:-dy})
    camera.updateProjectionMatrix()
    render()
  })
  observer.observe(canvas)
  controls.addEventListener('change', render)
  let model: THREE.Group | undefined
  let move: ReturnType<typeof motionFor>
  return {
    async load(result: Result, signal: AbortSignal, angled: boolean, reset: boolean) {
      const response = await fetch(result.variant.preview, {signal})
      if (!response.ok) throw new Error('Mesh unavailable')
      const bytes = await response.arrayBuffer()
      if (signal.aborted) return
      const next = readModel(bytes, result.item.group === 'motion/gears' || result.item.group === 'motion/gear-drives')
      if (model) { pivot.remove(model); dispose(model) }
      model = next
      move = motionFor(model, result)
      pivot.rotation.y = angled ? Math.PI / 3.6 : 0
      pivot.add(model)
      if (reset) controls.reset()
      render()
      return !!move
    },
    drive(degrees: number) {
      move?.(THREE.MathUtils.degToRad(degrees))
      render()
    },
    zoom(factor: number) {
      camera.zoom = THREE.MathUtils.clamp(camera.zoom * factor, controls.minZoom, controls.maxZoom)
      camera.updateProjectionMatrix()
      render()
    },
    reset: () => controls.reset(),
    dispose() {
      observer.disconnect()
      controls.dispose()
      if (model) dispose(model)
      lighting.dispose()
      renderer.dispose()
    }
  }
}
