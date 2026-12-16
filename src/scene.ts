import * as THREE from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { OBJLoader } from 'three/addons/loaders/OBJLoader.js'
import { decodeDeltas, unpackMesh } from './mesh-deltas.mjs'
import { buildGeometry } from './mesh-geometry.mjs'
import { createMeshDecoder } from './meshDecoder'
import { createDecodedPreviewLoader } from './decoded-preview.mjs'
import { driveMotion, setDriveRotation } from './drive'
import { chainMotion, instanceChainLinks, restoreChainLinks } from './chain'
import { beltPath, timingMotion } from './beltPath'
import { isDrive } from './model'
import { machineMotion } from './machineMotion'
import { adjustBrake } from './brake'
import { frameCycle, type Operation } from './robotCycle'
import type { Result, Variant } from './model'

const loadDecoded = createDecodedPreviewLoader()

type Decoder = ReturnType<typeof createMeshDecoder>

async function readModel(variant: Variant, decoder: Decoder, signal: AbortSignal, circular: boolean, robot: boolean) {
  const {colors,mesh,buffers} = await loadDecoded(variant,decoder,signal)
  signal.throwIfAborted()
  const group = buffers ? buildGeometry(buffers) : new OBJLoader().parse(unpackMesh(decodeDeltas(mesh)))
  group.traverse(node => {
    if (!(node instanceof THREE.Mesh)) return
    const name = node.material.name
    const [r,g,b] = colors[name] || [.68,.72,.78]
    const matte = robot || ['O_ring','Sealing_lip','Shoulder_washer','Steel_case','Belt',
      'Rubber_foot','Rubber_core','Polyurethane_pad','Bond_layer','Grommet','P_clip','Tie_mount',
      'Foam_pad','Lens','Clip','Plunger','Socket','Tube_plug','Sleeve_cap','Profile_cap','Fan_gasket',
      'Board','Impeller','Shroud','Grip','Fork','Header']
      .includes(name) || node.name.startsWith('Tooth ')
    const glazing = /^(Left|Right) window$/.test(node.name)
    node.material.dispose()
    node.material = new THREE.MeshStandardMaterial({
      ...(glazing && {transparent:true, opacity:.19, depthWrite:false}),
      color:new THREE.Color().setRGB(r,g,b,THREE.SRGBColorSpace),
      metalness:matte ? 0 : .83, roughness:matte ? .58 : node.name.startsWith('Ball ') ? .18 : .31,
      side: THREE.DoubleSide,
    })
  })
  if (colors.chainLinks) restoreChainLinks(group, colors.chainLinks)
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
        point.fromBufferAttribute(vertices, i)
        if (colors.chainLinks) point.applyMatrix4(child.matrixWorld)
        maxSq = Math.max(maxSq, point.distanceToSquared(center))
      }
    }
    if (maxSq > 0) radius = Math.sqrt(maxSq)
  }
  const scale = 1 / radius
  group.scale.setScalar(scale)
  group.position.copy(center).multiplyScalar(-scale)
  return group
}

// The wire is subpixel at the scale of the entire EDM frame.
// Attach a one-pixel centerline to each moving strand and pulley wrap.
// Derive it from the native mesh so zooming retains the actual wire diameter.
function markWire(model: THREE.Group) {
  for (const body of model.children) {
    if (!(body instanceof THREE.Mesh) || !/( (strand|wrap)$|^Inlet wire$|^Entry wire bend$)/.test(body.name)) continue
    body.geometry.computeBoundingBox()
    const {min,max} = body.geometry.boundingBox as THREE.Box3
    const x = (min.x+max.x)/2, y = (min.y+max.y)/2
    let points = [new THREE.Vector3(x,y,min.z),new THREE.Vector3(x,y,max.z)]
    if (body.name==='Inlet wire') {
      const z = (min.z+max.z)/2
      points = [new THREE.Vector3(min.x,y,z),new THREE.Vector3(max.x,y,z)]
    } else if (body.name==='Entry wire bend') {
      // The incoming horizontal run wraps a quarter turn into the brake.
      const radius = max.x-min.x-(max.y-min.y)/2
      points = Array.from({length:33},(_,k)=>{
        const a = Math.PI*k/64
        return new THREE.Vector3(min.x+radius*Math.sin(a),y,max.z-radius*Math.cos(a))
      })
    } else if (body.name.endsWith(' wrap')) {
      const lower = body.name==='Dancer wrap', z = lower ? max.z : min.z
      const radius = (max.x-min.x-max.y+min.y)/2
      points = Array.from({length:65},(_,k)=>{
        const a = Math.PI*k/64
        return new THREE.Vector3(x+radius*Math.cos(a),y,z+(lower?-1:1)*radius*Math.sin(a))
      })
    }
    body.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(points),
      new THREE.LineBasicMaterial({color:0xdf840c,toneMapped:false})))
  }
}

const headViews:Record<string,[number,number,number]> = {
  'Full assembly':[2,-6,3],
  'Brake':[0,-6,1],
  'Wire path':[1,-6,1],
  'Take-up':[2,-6,2],
  'Pay-off':[1,-6,2],
  'Upper gantry':[2,-4,6],
  'Lower gantry':[2,-4,6],
  'Workholding':[1,-3,6],
}

function dispose(model: THREE.Group) {
  model.traverse(node => {
    if (node instanceof THREE.InstancedMesh) node.dispose()
    if (node instanceof THREE.Mesh || node instanceof THREE.Line) {
      node.geometry.dispose()
      node.material.dispose()
    }
  })
}

// These stock files are exported from the assembly in its zero-pose frame.
// Reuse the finer surface under the same body name, preserving joints and
// material. If an optional preview is unavailable, keep the assembly mesh.
async function refineSurface(model: THREE.Group, variant: Variant, decoder: Decoder, signal: AbortSignal) {
  const detail=await readModel(variant,decoder,signal,false,true)
  if (signal.aborted) { dispose(detail); return }
  for (const node of detail.children) {
    const body=model.getObjectByName(node.name)
    if (!(body instanceof THREE.Mesh && node instanceof THREE.Mesh)) continue
    const original=body.geometry
    body.geometry=node.geometry
    node.geometry=original
  }
  dispose(detail)
}

// A pair of printed registration marks makes travel visible on the smooth
// continuous belt without adding any solid geometry to the model.
function movingBelt(mesh: THREE.Mesh, {options, specs}: Variant) {
  if (!(mesh.material instanceof THREE.MeshStandardMaterial)) return
  const r = parseFloat(options['Input diameter'] || specs['Input diameter']) / 2
  const R = parseFloat(specs['Output diameter']) / 2
  const c = parseFloat(options['Center distance'] || specs['Center distance'])
  const {length, point} = beltPath(r,R,c)
  const mark = new THREE.Vector3()
  mesh.material.onBeforeCompile = (shader: THREE.WebGLProgramParametersWithUniforms) => {
    shader.uniforms.beltMark = {value:mark}
    shader.vertexShader = 'varying vec2 beltPoint;\n' + shader.vertexShader.replace(
      '#include <begin_vertex>', '#include <begin_vertex>\nbeltPoint = position.xy;')
    shader.fragmentShader = 'uniform vec3 beltMark; varying vec2 beltPoint;\n' + shader.fragmentShader.replace(
      '#include <color_fragment>', `#include <color_fragment>
      vec2 delta = beltPoint - beltMark.xy;
      float u = dot(delta, vec2(-sin(beltMark.z),cos(beltMark.z)));
      float stripe = abs(abs(u)-1.6);
      float ink = (1.0 - smoothstep(0.35, 0.8 + fwidth(u), stripe)) * (1.0 - smoothstep(6.0,7.0,length(delta)));
      diffuseColor.rgb = mix(diffuseColor.rgb,vec3(0.68,0.79,0.94),ink);`)
  }
  const update = (angle: number) => {
    const {x,y,a} = point(length/4 + r*angle)
    mark.set(x,y,a)
  }
  update(0)
  return update
}

const hasMotion = (item: Result['item']) => isDrive(item) || item.family === 'differential' ||
  item.group === 'motion/reducers' || item.family === 'friction-drive' ||
  (item.group === 'motion/lead-screws' && item.source === 'Assembly')

function motionFor(model: THREE.Group, {item, variant}: Result) {
  if (!hasMotion(item)) return machineMotion(model,{item,variant})
  const motions = driveMotion(item.id, variant)
  const axes = model.children.map(mesh => {
    // Repeated planets carry their occurrence number in parentheses.
    const motion = motions[mesh.name.split(' (')[0]]
    if (!(mesh instanceof THREE.Mesh)) return
    if (!motion && item.group === 'motion/chain-drives') return chainMotion(mesh, variant)
    if (mesh.name === 'Belt') return movingBelt(mesh, variant)
    if (item.id === 'timing-belt-drive' && /^Tooth \d+$/.test(mesh.name)) {
      const pose = timingMotion(variant, Number(mesh.name.slice(6)))
      return (angle: number) => {
        const {x,y,a} = pose(angle)
        mesh.rotation.z = a
        mesh.position.set(x,y,0)
      }
    }
    if (!motion || !Number.isFinite(motion.spin) || motion.origin?.some(x => !Number.isFinite(x))) return
    // Explicit shaft origins account for offset and intersecting axes.
    const center = new THREE.Vector3()
    if (motion.origin) center.fromArray(motion.origin)
    else if (motion.orbit) {
      // An odd tooth count shifts a mesh's bounding-box center off its shaft.
      const index = Number(mesh.name.match(/:(\d+)\)$/)?.[1] || 1)
      const theta = (index-1) * 2*Math.PI / Number(variant.specs.Planets) +
        THREE.MathUtils.degToRad(parseFloat(variant.seat['Carrier phase'] || '0'))
      const radius = parseFloat(variant.seat['Planet pin circle'])/2
      center.set(radius*Math.cos(theta),radius*Math.sin(theta),0)
    } else {
      mesh.geometry.computeBoundingBox()
      mesh.geometry.boundingBox!.getCenter(center)
      center.z = 0
    }
    const shift = new THREE.Vector3()
    const z = new THREE.Vector3(0,0,1)
    return (angle: number) => {
      setDriveRotation(mesh.rotation, motion, angle)
      shift.copy(center).applyQuaternion(mesh.quaternion)
      mesh.position.copy(center).applyAxisAngle(z, (motion.orbit || 0) * angle).sub(shift)
      mesh.position.x += (motion.slide || 0) * angle
      mesh.position.z += (motion.axial || 0) * angle
    }
  })
  if (axes.length && axes.every(Boolean)) {
    const updateLinks = item.group === 'motion/chain-drives' && !item.operation ? instanceChainLinks(model) : undefined
    return (angle: number) => {
      axes.forEach(move => move!(angle))
      updateLinks?.()
    }
  }
}

export function createScene(renderer: THREE.WebGLRenderer, environment: THREE.Texture) {
  const canvas = renderer.domElement
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2))
  const scene = new THREE.Scene()
  scene.environment = environment
  scene.environmentIntensity = 1.15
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
  let disposed = false
  const render = () => { if (!disposed) renderer.render(scene, camera) }
  const observer = new ResizeObserver(() => {
    const {clientWidth:w, clientHeight:h} = canvas
    if (disposed || !h || !w) return
    renderer.setSize(w,h,false)
    const dx = Math.max(1,w/h) * 1.16
    const dy = Math.max(1,h/w) * 1.16
    Object.assign(camera,{left:-dx,right:dx,top:dy,bottom:-dy})
    camera.updateProjectionMatrix()
    render()
  })
  observer.observe(canvas)
  controls.addEventListener('change', render)
  const decoder = createMeshDecoder()
  let model: THREE.Group | undefined
  let move: ReturnType<typeof motionFor>
  let headView:string|undefined
  return {
    async load(result: Result, signal: AbortSignal, angled: boolean, reset: boolean, details: Variant[] = []) {
      const next = await readModel(result.variant, decoder, signal,
        result.item.group === 'motion/gears' || hasMotion(result.item),
        result.item.group.startsWith('robotics/') || result.item.group.startsWith('cnc/machine'))
      if (disposed || signal.aborted) { dispose(next); return }
      if (details.length) {
        await Promise.allSettled(details.map(variant=>refineSurface(next,variant,decoder,signal)))
        if (disposed || signal.aborted) { dispose(next); return }
      }
      if (model) { pivot.remove(model); dispose(model) }
      model = next
      move = motionFor(model, result)
      const {id, group} = result.item
      if (group === 'cnc/machines/edm') markWire(model)
      headView = model.getObjectByName('Brake lever') ? 'Full assembly' : undefined
      // Stand housings on their feet and show the open end of long sections.
      pivot.rotation.set(group === 'motion/shaft-supports' ? Math.PI/2 : 0,
        group === 'enclosures/sections' ? -Math.PI/5 : angled ? Math.PI/3.6 : 0, 0)
      pivot.add(model)
      if (reset) {
        // Look into the toothed faces of right-angle pairs, away from the hubs.
        if (id === 'cycloidal-actuator') controls.position0.set(1,-2,5)
        else if (headView) controls.position0.set(...headViews[headView])
        else if (group === 'cnc/machines/edm') controls.position0.set(1.4,-5,1.25)
        else if (group === 'cnc/machines/closedprinters') controls.position0.set(1,-5,1.5)
        else if (group === 'robotics/mobile' || result.item.machine) controls.position0.set(3,-5,2.5)
        else if (group === 'robotics/robots') controls.position0.set(4,-6,3.5)
        else if (id === 'hypoid-gear-pair') controls.position0.set(-4,5,-1.5)
        else if (id === 'right-angle-reducer') controls.position0.set(2,-6,2.2)
        else if (id === 'inline-speed-reducer') controls.position0.set(2,-4,6)
        else if (id === 'hydraulic-door-closer') controls.position0.set(1,-5,6)
        else if (id === 's-hook' || result.item.family === 'kinematic') controls.position0.set(1,-2,7)
        else if (group === 'motion/shaft-supports') controls.position0.set(2,-6,3.5)
        else if (group === 'enclosures/fan-mounts' || group === 'enclosures/ventilation' ||
                 group === 'enclosures/joining-plates' || group === 'electronics/boards' ||
                 group === 'mechanisms/handwheels' || id === 'encoder-disc') controls.position0.set(2,-3,7)
        else if (group === 'enclosures/sections') controls.position0.set(0,4,6)
        else if (result.item.family === 'extrusion') controls.position0.set(2,-3,7)
        else if (['miter-gear-pair','bevel-gear-pair','spiral-bevel-gear-pair'].includes(id)) {
          controls.position0.set(-4,5,-4)
        } else if (group === 'motion/belt-drives' || group === 'motion/chain-drives') {
          controls.position0.set(2,-5,5.4)
        } else controls.position0.set(2,-5,3.8)
        controls.reset()
      }
      render()
      return !!move
    },
    drive(degrees: number) {
      move?.(THREE.MathUtils.degToRad(degrees))
      render()
    },
    brake(turns:number, release:number) {
      if (!model) return
      adjustBrake(model,turns,release)
      render()
    },
    showAssembly(op:Operation,inside:boolean,names?:string[],view='') {
      if (!model) return
      if (headView && headView!==(view || 'Full assembly')) {
        headView=view || 'Full assembly'
        controls.position0.set(...(headViews[headView] ?? headViews['Full assembly']))
        controls.reset()
      }
      const selection=names && new Set(names)
      const covered=new Set(inside ? op.covers : [])
      // Approach the two orthogonal banks from their open sides. The
      // retainer's spanner holes are on the underside of the upper die.
      const straightener=selection?.has('Y roll 1')
      const die=selection?.has('Upper diamond guide')
      const seat=die && !selection?.has('Upper guide cartridge')
      pivot.rotation.z=straightener ? Math.PI/3 : 0
      pivot.rotation.x=seat ? -Math.PI/3 : 0
      // Keep the continuous strand in view without fitting the camera to its full length.
      const showStrand=die || straightener || selection?.has('Capstan roller') || selection?.has('Upper guide die')
      // A saved Inside file permits manual drags. The live preview still
      // solves the variable spans, so keep the moving belts and wire intact.
      if (op.flex?.length) {
        covered.delete('Cutting strand')
        for (const run of op.flex) covered.delete(run.body)
      }
      const trace = !!headView && ['Wire path','Pay-off','Take-up','Wire guides'].includes(view)
      for (const mesh of model.children) {
        // Show the wire through flanges and guide blocks in inspection views.
        if (headView) for (const line of mesh.children) {
          if (!(line instanceof THREE.Line && line.material instanceof THREE.LineBasicMaterial)) continue
          line.material.depthTest=!trace
          line.material.depthWrite=!trace
          line.renderOrder=trace ? 1 : 0
        }
        const wire = (showStrand && mesh.name==='Cutting strand') ||
          (['Brake','Pay-off','Wire guides'].includes(view) && mesh.name==='Rising strand') ||
          (['Take-up','Wire guides'].includes(view) && mesh.name==='Winding strand')
        mesh.visible=(!selection || selection.has(mesh.name) || wire) && !covered.has(mesh.name)
      }
      if (seat && inside) for (const name of covered) selection?.delete(name)
      frameCycle(model,op,selection)
      render()
    },
    zoom(factor: number) {
      camera.zoom = THREE.MathUtils.clamp(camera.zoom * factor, controls.minZoom, controls.maxZoom)
      camera.updateProjectionMatrix()
      render()
    },
    reset: () => controls.reset(),
    dispose() {
      disposed = true
      decoder.dispose()
      observer.disconnect()
      controls.removeEventListener('change', render)
      controls.dispose()
      if (model) dispose(model)
      pivot.clear()
      model = undefined
      move = undefined
    }
  }
}
