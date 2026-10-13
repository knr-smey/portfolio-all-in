<script setup lang="ts">
import { useLoop, useTres } from '@tresjs/core'
import { gsap } from 'gsap'
import {
  AdditiveBlending,
  BufferAttribute,
  BufferGeometry,
  Group,
  MathUtils,
  Points,
  ShaderMaterial,
  Vector2,
  type PerspectiveCamera,
} from 'three'
import { faceFragmentShader, faceVertexShader } from '~/shaders/face'

export interface PointerState {
  /** Normalised device coords, -1 to 1 */
  x: number
  y: number
  active: boolean
}

const props = withDefaults(
  defineProps<{
    src: string
    /** Pixel sampling step: 3 desktop, 5 mobile. Lower = denser. */
    step: number
    /** Base point size in pixels (at distance 1) */
    size?: number
    /** Portrait height in world units (the screen is about 4.8 units tall) */
    height?: number
    position?: [number, number, number]
    scale?: number
    pointer: PointerState
    /** 0 at top of page → 1 after one screen of scrolling */
    scroll: number
  }>(),
  { size: 22, height: 4, position: () => [0, 0, 0], scale: 1 },
)

const emit = defineEmits<{ ready: [] }>()

const MOUSE_RADIUS_EASE = 6 // how fast the repel point follows the cursor
const ROTATE_EASE = 3

const uniforms = {
  uTime: { value: 0 },
  uIntro: { value: 0 },
  uScroll: { value: 0 },
  uMouse: { value: new Vector2(99, 99) },
  uMouseStrength: { value: 0 },
  uPixelRatio: { value: 1 },
  uSize: { value: props.size },
}

const geometry = new BufferGeometry()
const material = new ShaderMaterial({
  vertexShader: faceVertexShader,
  fragmentShader: faceFragmentShader,
  uniforms,
  transparent: true,
  depthWrite: false,
  blending: AdditiveBlending,
})
const points = new Points(geometry, material)
points.frustumCulled = false

const group = new Group()
group.add(points)

watchEffect(() => {
  group.position.set(...props.position)
  group.scale.setScalar(props.scale)
  uniforms.uSize.value = props.size
})

const { sample } = useFaceParticles()
let introTween: gsap.core.Tween | null = null

async function build() {
  const data = await sample(props.src, { step: props.step, height: props.height })
  geometry.setAttribute('position', new BufferAttribute(data.targets, 3))
  geometry.setAttribute('aScatter', new BufferAttribute(data.scatter, 3))
  geometry.setAttribute('aColor', new BufferAttribute(data.colors, 3))
  geometry.setAttribute('aRandom', new BufferAttribute(data.randoms, 1))
  geometry.setAttribute('aBright', new BufferAttribute(data.brights, 1))
  geometry.computeBoundingSphere()

  if (!introTween) {
    introTween = gsap.to(uniforms.uIntro, { value: 1, duration: 2.2, ease: 'power3.out' })
    emit('ready')
  }
}

onMounted(() => {
  build().catch((err) => console.error('[FaceParticles] could not load portrait', err))
})

// Rebuild when the density changes (e.g. resizing across the mobile breakpoint)
watch(() => [props.src, props.step, props.height], build)

const { camera } = useTres()
const { onBeforeRender } = useLoop()
const mouseTarget = new Vector2()

onBeforeRender(({ elapsed, delta }) => {
  uniforms.uTime.value = elapsed
  uniforms.uScroll.value = props.scroll
  uniforms.uPixelRatio.value = Math.min(window.devicePixelRatio, 2)

  // Map the pointer onto the z=0 plane, then into the portrait's local space
  const cam = camera.value as PerspectiveCamera | undefined
  if (cam?.isPerspectiveCamera) {
    const viewH = 2 * Math.tan(MathUtils.degToRad(cam.fov / 2)) * cam.position.z
    const viewW = viewH * cam.aspect
    mouseTarget.set(
      ((props.pointer.x * viewW) / 2 - group.position.x) / group.scale.x,
      ((props.pointer.y * viewH) / 2 - group.position.y) / group.scale.y,
    )
  }

  // Frame-rate independent smoothing: particles ease away and spring back
  const mk = 1 - Math.exp(-MOUSE_RADIUS_EASE * delta)
  uniforms.uMouse.value.lerp(mouseTarget, mk)
  uniforms.uMouseStrength.value = MathUtils.lerp(uniforms.uMouseStrength.value, props.pointer.active ? 1 : 0, mk)

  // Slowly turn the portrait toward the cursor
  const rk = 1 - Math.exp(-ROTATE_EASE * delta)
  group.rotation.y = MathUtils.lerp(group.rotation.y, props.pointer.x * 0.18, rk)
  group.rotation.x = MathUtils.lerp(group.rotation.x, -props.pointer.y * 0.1, rk)
})

onBeforeUnmount(() => {
  introTween?.kill()
  geometry.dispose()
  material.dispose()
})
</script>

<template>
  <primitive :object="group" />
</template>
