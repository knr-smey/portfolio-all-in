// The 3D velvet curtain behind NewYearCurtain.vue. Loaded with import() only when the curtain shows,
// so three.js stays out of the normal page bundle.
import * as THREE from 'three'

export interface CurtainOptions {
  /** Fabric and trim colours (CSS colours, read from the theme tokens) */
  color: string
  trim: string
  /** Light theme: softer, cooler light */
  light: boolean
  /** 0 closed to 1 open, where the curtain starts (1 = it swings shut when shown) */
  startOpen: number
  /** The visitor tapped the curtain or dragged it far enough to open */
  onOpenRequest: () => void
  /** The curtain has finished opening */
  onOpened: () => void
  /** First frame drawn */
  onReady: () => void
  /** Reduced motion: no sway, no spring; the fabric only moves under the visitor's finger */
  still: boolean
}

export interface Curtain {
  setTarget: (open: number) => void
  dispose: () => void
}

const PLEATS = 9
const DEPTH = 0.075
const SWAY = 0.01

const clamp = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v))

// Soft vertical pile streaks, used as a bump map
function pileTexture() {
  const size = 256
  const canvas = document.createElement('canvas')
  canvas.width = canvas.height = size
  const g = canvas.getContext('2d')!
  const img = g.createImageData(size, size)
  const cols = Array.from({ length: size }, () => Math.random())
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const n = 128 + (cols[x]! - 0.5) * 40 + (Math.random() - 0.5) * 10
      const i = (y * size + x) * 4
      img.data[i] = img.data[i + 1] = img.data[i + 2] = n
      img.data[i + 3] = 255
    }
  }
  g.putImageData(img, 0, 0)
  const tex = new THREE.CanvasTexture(canvas)
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping
  tex.repeat.set(4, 6)
  tex.anisotropy = 4
  return tex
}

/** Throws when WebGL is not available; the caller keeps the CSS curtain then. */
export function createCurtain(surface: HTMLElement, host: HTMLElement, opts: CurtainOptions): Curtain {
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' })
  renderer.toneMapping = THREE.ACESFilmicToneMapping
  renderer.toneMappingExposure = opts.light ? 0.92 : 0.95
  renderer.setClearColor(0x000000, 0)
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = THREE.PCFSoftShadowMap
  let pixelRatio = Math.min(window.devicePixelRatio || 1, 2)
  renderer.setPixelRatio(pixelRatio)
  const canvas = renderer.domElement
  canvas.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;display:block'
  host.appendChild(canvas)

  const scene = new THREE.Scene()
  const camera = new THREE.PerspectiveCamera(35, 1, 0.1, 60)
  camera.position.set(0, 0, 6)

  // Physically based lights: intensities are in candela, hence the factor of PI
  const PI = Math.PI
  const hemi = new THREE.HemisphereLight(opts.light ? 0xf3efe6 : 0x5a4034, 0x0a0605, (opts.light ? 0.7 : 0.55) * PI)
  const key = new THREE.SpotLight(opts.light ? 0xffffff : 0xffd6a8, (opts.light ? 1 : 1.15) * PI, 0, 0.75, 0.85, 0)
  key.castShadow = true
  key.shadow.bias = -0.0006
  key.shadow.normalBias = 0.02
  const keyTarget = new THREE.Object3D()
  key.target = keyTarget
  const under = new THREE.DirectionalLight(opts.light ? 0xfff1e0 : 0xff9a4d, (opts.light ? 0.35 : 0.9) * PI)
  scene.add(hemi, key, keyTarget, under)

  // Lays the curtain's shadow over the page behind while it opens
  const shadowCatcher = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShadowMaterial({ opacity: 0.35 }))
  shadowCatcher.position.z = -0.9
  shadowCatcher.receiveShadow = true
  scene.add(shadowCatcher)

  const color = new THREE.Color(opts.color)
  const pile = pileTexture()
  const velvet = new THREE.MeshPhysicalMaterial({
    color,
    side: THREE.DoubleSide,
    roughness: 0.82,
    metalness: 0,
    sheen: 1,
    sheenRoughness: 0.4,
    sheenColor: color.clone().lerp(new THREE.Color(0xffffff), 0.18),
    bumpMap: pile,
    bumpScale: 0.012,
  })
  const pelmet = new THREE.Mesh(
    new THREE.BoxGeometry(1, 1, 1),
    new THREE.MeshStandardMaterial({ color: color.clone().multiplyScalar(0.8), roughness: 0.9, bumpMap: pile }),
  )
  const trim = new THREE.Mesh(
    new THREE.BoxGeometry(1, 1, 1),
    new THREE.MeshStandardMaterial({ color: new THREE.Color(opts.trim), metalness: 0.6, roughness: 0.4 }),
  )
  scene.add(pelmet, trim)

  const s = {
    cur: opts.startOpen,
    target: opts.startOpen,
    vel: 0,
    motion: 0,
    visW: 1,
    visH: 1,
    w: 1,
    h: 1,
    pleats: PLEATS,
    small: false,
  }

  let panels: { side: -1 | 1; mesh: THREE.Mesh; uv: Float32Array }[] = []

  function buildPanels() {
    panels.forEach((p) => {
      scene.remove(p.mesh)
      p.mesh.geometry.dispose()
    })
    const segX = s.small ? 72 : 128
    const segY = s.small ? 30 : 46
    panels = ([-1, 1] as const).map((side) => {
      const geo = new THREE.PlaneGeometry(1, 1, segX, segY)
      const mesh = new THREE.Mesh(geo, velvet)
      mesh.castShadow = true
      mesh.frustumCulled = false
      scene.add(mesh)
      return { side, mesh, uv: (geo.attributes.uv!.array as Float32Array).slice() }
    })
    const size = s.small ? 512 : 1024
    key.shadow.mapSize.set(size, size)
    key.shadow.map?.dispose()
    key.shadow.map = null
  }

  // Sizes in world units at z = 0, so the curtain always fills the screen
  function dims() {
    const hw = s.visW / 2
    const hh = s.visH / 2
    return { hw, hh, outer: hw * 1.04, Wp: hw * 1.06, H: s.visH * 1.04, top: hh * 1.02 }
  }

  // Gathered tight at the top when open, flaring out at the hem
  function panelWidth(o: number, drop: number, d: ReturnType<typeof dims>) {
    const gathered = d.Wp * (s.small ? 0.09 + 0.07 * drop * drop : 0.12 + 0.1 * drop * drop)
    return d.Wp + (gathered - d.Wp) * o
  }

  function resize() {
    const r = host.getBoundingClientRect()
    s.w = Math.max(1, r.width)
    s.h = Math.max(1, r.height)
    const small = s.w < 700
    const rebuild = !panels.length || small !== s.small
    s.small = small
    renderer.setSize(s.w, s.h, false)
    camera.aspect = s.w / s.h
    camera.updateProjectionMatrix()
    s.visH = 2 * Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)) * camera.position.z
    s.visW = s.visH * camera.aspect
    if (rebuild) buildPanels()
    s.pleats = Math.max(5, Math.round(PLEATS * Math.sqrt(Math.min(camera.aspect, 1.8) / 1.6)))

    const d = dims()
    const pelH = s.visH * 0.06
    pelmet.scale.set(s.visW * 1.12, pelH, 0.22)
    pelmet.position.set(0, d.hh - pelH / 2 + s.visH * 0.01, 0.16)
    trim.scale.set(s.visW * 1.12, pelH * 0.08, 0.24)
    trim.position.set(0, pelmet.position.y - pelH / 2, 0.17)
    shadowCatcher.scale.set(s.visW * 2.5, s.visH * 2.5, 1)
    key.position.set(s.visW * 0.12, s.visH * 0.75, 4.5)
    keyTarget.position.set(0, -s.visH * 0.05, -0.9)
    under.position.set(0, -s.visH, 3)
  }

  function deform(p: (typeof panels)[number], t: number, d: ReturnType<typeof dims>) {
    const attr = p.mesh.geometry.attributes.position!
    const pos = attr.array as Float32Array
    const uv = p.uv
    const o = clamp(s.cur, 0, 1)
    const N = s.pleats
    const lag = clamp(s.vel, -4, 4) * 0.05 * d.hw
    const amp = opts.still ? 0 : (SWAY + s.motion * 0.018) * d.hw
    for (let i = 0, n = uv.length / 2; i < n; i++) {
      const ux = uv[i * 2]!
      const vy = uv[i * 2 + 1]!
      const k = p.side < 0 ? ux : 1 - ux // 0 at the outer edge, 1 at the inner edge
      const drop = 1 - vy // 0 at the rod, 1 at the hem
      const width = panelWidth(o, drop, d)
      const comp = d.Wp / width
      let x = -d.outer + k * width + lag * drop * drop * k // the hem trails behind the moving edge

      const ph = k * N * Math.PI * 2
      const depth = DEPTH * d.hw * Math.min(2.6, 0.7 + 0.3 * comp)
      let z = (Math.sin(ph) + 0.22 * Math.sin(2 * ph + 0.6)) * depth * (0.85 + 0.15 * drop)

      const a = amp * Math.pow(drop, 1.5)
      z += a * (Math.sin(t * 1.15 + k * 3.1 + vy * 2.4) * 0.65 + Math.sin(t * 0.63 + k * 7.3 + p.side) * 0.35)
      x += a * 0.35 * Math.sin(t * 0.9 + vy * 3 + k * 2)
      const y = d.top - drop * d.H + o * 0.06 * d.hh * drop * drop * drop * k

      pos[i * 3] = p.side < 0 ? x : -x
      pos[i * 3 + 1] = y
      pos[i * 3 + 2] = z
    }
    attr.needsUpdate = true
    p.mesh.geometry.computeVertexNormals()
  }

  /* ---------- Dragging the fabric ---------- */

  // Which panel is under a screen point: -1 left, 1 right, 0 the gap
  function hit(clientX: number, clientY: number) {
    const r = host.getBoundingClientRect()
    const d = dims()
    const wx = (((clientX - r.left) / r.width) * 2 - 1) * d.hw
    const wy = -(((clientY - r.top) / r.height) * 2 - 1) * d.hh
    const width = panelWidth(clamp(s.cur, 0, 1), clamp((d.top - wy) / d.H, 0, 1), d)
    if (wx < -d.outer + width) return -1
    if (wx > d.outer - width) return 1
    return 0
  }

  let drag: { side: number; startX: number; startT: number; lastX: number; lastT: number; v: number; moved: number; id: number } | null = null

  function onDown(e: PointerEvent) {
    if ((e.target as HTMLElement).closest('button') || (e.pointerType === 'mouse' && e.button !== 0)) return
    const side = hit(e.clientX, e.clientY)
    if (!side) return
    drag = { side, startX: e.clientX, startT: s.target, lastX: e.clientX, lastT: performance.now(), v: 0, moved: 0, id: e.pointerId }
    surface.setPointerCapture(e.pointerId)
    surface.style.cursor = 'grabbing'
  }

  function onMove(e: PointerEvent) {
    if (!drag) {
      if (e.pointerType === 'mouse') surface.style.cursor = !(e.target as HTMLElement).closest('button') && hit(e.clientX, e.clientY) ? 'grab' : ''
      return
    }
    if (e.pointerId !== drag.id) return
    const dxWorld = ((e.clientX - drag.startX) / s.w) * s.visW
    const dir = drag.side < 0 ? -1 : 1
    s.target = clamp(drag.startT + (dir * dxWorld) / (dims().Wp * 0.8), 0, 1)
    const now = performance.now()
    drag.v = drag.v * 0.6 + ((((e.clientX - drag.lastX) / s.w) * dir) / Math.max(1, now - drag.lastT)) * 1000 * 0.4
    drag.moved = Math.max(drag.moved, Math.abs(e.clientX - drag.startX))
    drag.lastX = e.clientX
    drag.lastT = now
  }

  function onUp(e: PointerEvent) {
    if (!drag || e.pointerId !== drag.id) return
    const { moved, v } = drag
    drag = null
    surface.style.cursor = ''
    // A tap, a flick open, or dragged over a third of the way: open it. Otherwise it falls shut.
    if (moved < 6 || v > 1.2 || (v > -1.2 && s.target > 0.35)) opts.onOpenRequest()
    else s.target = 0
  }

  surface.addEventListener('pointerdown', onDown)
  surface.addEventListener('pointermove', onMove)
  surface.addEventListener('pointerup', onUp)
  surface.addEventListener('pointercancel', onUp)

  const ro = new ResizeObserver(resize)
  ro.observe(host)
  resize()

  /* ---------- Loop ---------- */

  let raf = 0
  let last = performance.now()
  let frames = 0
  let fpsT = last
  let slow = 0
  let ready = false
  let opened = false

  function frame(now: number) {
    raf = requestAnimationFrame(frame)
    const dt = Math.min(1 / 30, (now - last) / 1000)
    last = now

    if (opts.still) {
      s.cur = s.target
      s.vel = 0
    } else {
      const stiff = drag ? 320 : 48
      s.vel += ((s.target - s.cur) * stiff - s.vel * 2 * Math.sqrt(stiff) * 0.92) * dt
      s.cur += s.vel * dt
    }
    s.motion += (Math.min(Math.abs(s.vel), 3) - s.motion) * (1 - Math.exp(-dt * 3))

    const d = dims()
    panels.forEach(p => deform(p, now / 1000, d))
    renderer.render(scene, camera)

    if (!ready) {
      ready = true
      opts.onReady()
    }
    if (!opened && s.target === 1 && s.cur > 0.97) {
      opened = true
      opts.onOpened()
    }

    // Drop to 1x pixels if the device can't keep up
    frames++
    if (now - fpsT >= 500) {
      slow = (frames * 1000) / (now - fpsT) < 45 ? slow + 1 : 0
      if (slow >= 4 && pixelRatio > 1) {
        pixelRatio = 1
        renderer.setPixelRatio(1)
        resize()
      }
      frames = 0
      fpsT = now
    }
  }
  raf = requestAnimationFrame(frame)

  return {
    setTarget(open) {
      s.target = clamp(open, 0, 1)
      if (open < 1) opened = false
    },
    dispose() {
      cancelAnimationFrame(raf)
      ro.disconnect()
      surface.removeEventListener('pointerdown', onDown)
      surface.removeEventListener('pointermove', onMove)
      surface.removeEventListener('pointerup', onUp)
      surface.removeEventListener('pointercancel', onUp)
      surface.style.cursor = ''
      panels.forEach(p => p.mesh.geometry.dispose())
      velvet.dispose()
      pile.dispose()
      renderer.dispose()
      canvas.remove()
    },
  }
}
