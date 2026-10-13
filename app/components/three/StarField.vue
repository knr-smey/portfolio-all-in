<script setup lang="ts">
import { useLoop } from '@tresjs/core'
import { BufferAttribute, BufferGeometry, Points, PointsMaterial } from 'three'

const props = withDefaults(defineProps<{ count?: number }>(), { count: 1200 })

const geometry = new BufferGeometry()
const material = new PointsMaterial({
  color: '#9c9cb8',
  size: 0.035,
  sizeAttenuation: true,
  transparent: true,
  opacity: 0.6,
  depthWrite: false,
})
const stars = new Points(geometry, material)

function fill(count: number) {
  const positions = new Float32Array(count * 3)
  for (let i = 0; i < count; i++) {
    // Spread on a thick shell around the camera, mostly behind the portrait
    const r = 6 + Math.random() * 18
    const theta = Math.random() * Math.PI * 2
    const phi = Math.acos(Math.random() * 2 - 1)
    positions[i * 3] = r * Math.sin(phi) * Math.cos(theta)
    positions[i * 3 + 1] = r * Math.sin(phi) * Math.sin(theta)
    positions[i * 3 + 2] = r * Math.cos(phi) - 6
  }
  geometry.setAttribute('position', new BufferAttribute(positions, 3))
}

watch(() => props.count, fill, { immediate: true })

const { onBeforeRender } = useLoop()
onBeforeRender(({ delta }) => {
  stars.rotation.y += delta * 0.01
  stars.rotation.x += delta * 0.003
})

onBeforeUnmount(() => {
  geometry.dispose()
  material.dispose()
})
</script>

<template>
  <primitive :object="stars" />
</template>
