import { NeutralToneMapping, PMREMGenerator, WebGLRenderer } from 'three'
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js'

function destroyRenderer(renderer: WebGLRenderer) {
  renderer.dispose()
  if (!renderer.getContext().isContextLost()) renderer.forceContextLoss()
}

function create() {
  const renderer = new WebGLRenderer({alpha:true, antialias:true})
  try {
    // Keep reflected highlights on broad faces below the white background.
    renderer.toneMapping = NeutralToneMapping
    renderer.toneMappingExposure = .76
    const pmrem = new PMREMGenerator(renderer)
    const room = new RoomEnvironment()
    try {
      return {renderer, lighting:pmrem.fromScene(room,.025)}
    } finally {
      room.dispose()
      pmrem.dispose()
    }
  } catch (error) {
    destroyRenderer(renderer)
    throw error
  }
}

// Only the context and its prefiltered room survive a short trip through the
// catalog. Never retain a scene, camera, model, controls or viewer callback.
type Surface = ReturnType<typeof create>
let idle: Surface | undefined
let timer: number | undefined

function takeIdle() {
  const surface = idle
  if (surface) {
    idle = undefined
    window.clearTimeout(timer)
    surface.renderer.domElement.removeEventListener('webglcontextlost',expire)
  }
  return surface
}

function destroy({renderer,lighting}: Surface) {
  lighting.dispose()
  destroyRenderer(renderer)
}

function expire() {
  const surface = takeIdle()
  if (surface) destroy(surface)
}

export function acquireRenderer() {
  const surface = takeIdle()
  if (surface) {
    if (!surface.renderer.getContext().isContextLost()) return surface
    destroy(surface)
  }
  return create()
}

export function releaseRenderer(surface: Surface, reusable: boolean) {
  const {renderer} = surface
  const canvas = renderer.domElement
  canvas.remove()
  canvas.removeAttribute('aria-label')
  if (!reusable || renderer.getContext().isContextLost()) return destroy(surface)
  expire()
  renderer.renderLists.dispose()
  renderer.setSize(1,1,false)
  idle = surface
  canvas.addEventListener('webglcontextlost',expire)
  timer = window.setTimeout(expire,30_000)
}
