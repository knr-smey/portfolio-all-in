export const faceVertexShader = /* glsl */ `
uniform float uTime;
uniform float uIntro;
uniform float uScroll;
uniform vec2 uMouse;
uniform float uMouseStrength;
uniform float uPixelRatio;
uniform float uSize;

attribute vec3 aScatter;
attribute vec3 aColor;
attribute float aRandom;
attribute float aBright;

varying vec3 vColor;
varying float vAlpha;

void main() {
  // Intro: each particle starts a little later than the last, then eases into place
  float p = clamp((uIntro - aRandom * 0.3) / 0.7, 0.0, 1.0);
  float intro = smoothstep(0.0, 1.0, p);
  vec3 pos = mix(aScatter, position, intro);

  // Idle breathing
  float phase = aRandom * 6.2831;
  pos.x += sin(uTime * 0.8 + phase) * 0.015;
  pos.y += cos(uTime * 0.7 + phase * 2.0) * 0.015;
  pos.z += sin(uTime * 0.5 + phase * 3.0) * 0.03;

  // Mouse repel (uMouse is in the portrait's local space)
  vec2 away = pos.xy - uMouse;
  float dist = length(away);
  float force = (1.0 - smoothstep(0.0, 0.7, dist)) * uMouseStrength;
  pos.xy += normalize(away + 1e-5) * force * 0.35;
  pos.z += force * 0.25;

  // Scroll dissolve: drift back out toward the scatter position
  float s = smoothstep(0.0, 1.0, uScroll);
  pos = mix(pos, aScatter * 1.2, s * (0.35 + aRandom * 0.65));

  vec4 mvPosition = modelViewMatrix * vec4(pos, 1.0);
  gl_Position = projectionMatrix * mvPosition;

  // Halftone: bright pixels → big, bright dots; dark pixels → small, faint dots.
  // This shading is what makes the face readable. Size also shrinks with distance.
  float tone = mix(0.35, 1.25, aBright);
  gl_PointSize = uSize * uPixelRatio * tone * (0.85 + aRandom * 0.3) / -mvPosition.z;

  vColor = aColor;
  vAlpha = (1.0 - s * 0.9) * (0.3 + 0.7 * intro) * mix(0.3, 1.0, aBright);
}
`

export const faceFragmentShader = /* glsl */ `
varying vec3 vColor;
varying float vAlpha;

void main() {
  float d = length(gl_PointCoord - 0.5);
  if (d > 0.5) discard;
  // Solid core with a short soft edge, so neighbouring dots don't blur together
  float glow = 1.0 - smoothstep(0.15, 0.5, d);
  gl_FragColor = vec4(vColor, glow * vAlpha);
}
`
