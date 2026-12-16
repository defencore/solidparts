import { decodeMesh } from './mesh-buffers.mjs'

type Buffers = ReturnType<typeof decodeMesh>

// Scope the worker to the viewer. Small meshes and plain OBJ previews avoid
// startup overhead. Optional refinement meshes can finish independently.
export function createMeshDecoder() {
  let worker: Worker | undefined
  let disabled = typeof Worker === 'undefined'
  let sequence = 0
  const jobs = new Map<number, {finish:(value:Buffers) => void, fail:() => void}>()

  function stop() {
    worker?.terminate()
    worker = undefined
  }
  function unavailable() {
    disabled = true
    stop()
    for (const job of jobs.values()) job.fail()
  }
  function start() {
    const next = new Worker(new URL('./mesh-worker.mjs',import.meta.url), {type:'module'})
    next.onmessage = ({data}) => jobs.get(data.id)?.finish(data.result)
    next.onerror = event => {
      event.preventDefault()
      unavailable()
    }
    next.onmessageerror = unavailable
    return next
  }

  async function decode(bytes: Uint8Array, signal: AbortSignal): Promise<Buffers> {
    signal.throwIfAborted()
    if (disabled || bytes.length < 2*1024*1024 || (bytes[0] !== 1 && bytes[0] !== 2))
      return decodeMesh(bytes)
    try {
      worker ??= start()
    } catch {
      disabled = true
      return decodeMesh(bytes)
    }
    const id = ++sequence
    try {
      return await new Promise<Buffers>((resolve,reject) => {
        function clean() {
          jobs.delete(id)
          signal.removeEventListener('abort',cancel)
        }
        function cancel() {
          clean()
          if (!jobs.size) stop()
          reject(signal.reason)
        }
        signal.addEventListener('abort',cancel)
        jobs.set(id, {
          finish(value) { clean(); resolve(value) },
          fail() { clean(); reject(new Error('Mesh worker unavailable')) }
        })
        // Keep the input for an inline retry if the worker script fails to
        // load. The larger decoded buffers transfer back without copying.
        try { worker!.postMessage({id,bytes}) } catch { unavailable() }
      })
    } catch {
      signal.throwIfAborted()
      return decodeMesh(bytes)
    }
  }

  return {decode, dispose:unavailable}
}
