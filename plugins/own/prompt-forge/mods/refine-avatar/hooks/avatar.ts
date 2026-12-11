import type { Phase } from '../types'

// Forge, the refine helper's mascot: a small robot whose prop and motion follow what the helper is doing.
// Pure CSS animation inside the SVG, so the desktop app animates it without redraws.
export type Pose = Phase | 'finalizing'

const C = { navy: '#0f2942', body: '#1e3a5f', face: '#e8f1fb', emerald: '#059669', azure: '#0284c7', amber: '#d97706', paper: '#ffffff', line: '#94a3b8' }

const PROPS: Record<Pose, string> = {
  thinking: `
    <g class="bubbles">
      <circle class="b1" cx="78" cy="18" r="2.5" fill="${C.azure}"/>
      <circle class="b2" cx="86" cy="11" r="3.5" fill="${C.azure}"/>
      <circle class="b3" cx="97" cy="6" r="5" fill="${C.azure}"/>
    </g>`,
  searching: `
    <g class="lens">
      <circle cx="0" cy="0" r="7" fill="${C.face}" fill-opacity=".35" stroke="${C.amber}" stroke-width="2.5"/>
      <line x1="5" y1="5" x2="11" y2="11" stroke="${C.amber}" stroke-width="3" stroke-linecap="round"/>
    </g>`,
  reading: `
    <g class="page">
      <rect x="62" y="36" width="20" height="24" rx="2" fill="${C.paper}" stroke="${C.line}"/>
      <rect class="l1" x="65" y="41" width="14" height="2" fill="${C.line}"/>
      <rect class="l2" x="65" y="46" width="12" height="2" fill="${C.line}"/>
      <rect class="l3" x="65" y="51" width="14" height="2" fill="${C.line}"/>
    </g>`,
  finalizing: `
    <g>
      <rect x="60" y="36" width="22" height="24" rx="2" fill="${C.paper}" stroke="${C.line}"/>
      <path class="ink" d="M64 42 H78 M64 47 H76 M64 52 H78" stroke="${C.emerald}" stroke-width="2" fill="none"/>
      <g class="pen"><rect x="-1.5" y="-10" width="3" height="10" rx="1" fill="${C.amber}" transform="rotate(30)"/></g>
      <path class="spark" d="M92 14 l2 5 5 2 -5 2 -2 5 -2 -5 -5 -2 5 -2z" fill="${C.amber}"/>
    </g>`,
}

const EYES: Record<Pose, string> = { thinking: 'up', searching: 'scan', reading: 'down', finalizing: 'happy' }

export function forgeSvg(pose: Pose): string {
  const eyes = EYES[pose]
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 108 68" width="108" height="68">
<style>
  .bot { animation: bob 1.6s ease-in-out infinite; transform-origin: 40px 60px }
  .ant { animation: glow 1.2s ease-in-out infinite }
  .eye { animation: blink 3.4s infinite; transform-box: fill-box; transform-origin: center }
  .pupils { animation: ${eyes === 'scan' ? 'scan 1.4s ease-in-out infinite' : 'none'} }
  .b1 { animation: pop 1.5s infinite } .b2 { animation: pop 1.5s .25s infinite } .b3 { animation: pop 1.5s .5s infinite }
  .lens { animation: sweep 1.4s ease-in-out infinite }
  .page { animation: tilt 2s ease-in-out infinite; transform-origin: 72px 60px }
  .l1 { animation: hl 1.8s infinite } .l2 { animation: hl 1.8s .6s infinite } .l3 { animation: hl 1.8s 1.2s infinite }
  .ink { stroke-dasharray: 46; animation: write 2.4s linear infinite }
  .pen { animation: pen 2.4s linear infinite }
  .spark { animation: twinkle 1.2s ease-in-out infinite; transform-box: fill-box; transform-origin: center }
  @keyframes bob { 50% { transform: translateY(-2.5px) } }
  @keyframes glow { 50% { fill: ${C.emerald}; opacity: .5 } }
  @keyframes blink { 0%, 92%, 100% { transform: scaleY(1) } 95% { transform: scaleY(.1) } }
  @keyframes scan { 0%, 100% { transform: translateX(-2px) } 50% { transform: translateX(2px) } }
  @keyframes pop { 0% { opacity: 0; transform: translateY(3px) } 40%, 70% { opacity: 1; transform: none } 100% { opacity: 0 } }
  @keyframes sweep { 0%, 100% { transform: translate(70px, 44px) rotate(-10deg) } 50% { transform: translate(94px, 34px) rotate(10deg) } }
  @keyframes tilt { 50% { transform: rotate(-4deg) } }
  @keyframes hl { 0%, 30% { fill: ${C.azure} } 40%, 100% { fill: ${C.line} } }
  @keyframes write { from { stroke-dashoffset: 46 } 70%, to { stroke-dashoffset: 0 } }
  @keyframes pen { 0% { transform: translate(64px, 42px) } 23% { transform: translate(78px, 42px) } 24% { transform: translate(64px, 47px) } 46% { transform: translate(76px, 47px) } 47% { transform: translate(64px, 52px) } 70%, 100% { transform: translate(78px, 52px) } }
  @keyframes twinkle { 50% { transform: scale(.4) rotate(45deg); opacity: .4 } }
  @media (prefers-reduced-motion: reduce) { * { animation: none !important } }
</style>
<g class="bot">
  <line x1="40" y1="10" x2="40" y2="4" stroke="${C.navy}" stroke-width="2"/>
  <circle class="ant" cx="40" cy="3.5" r="3" fill="${C.amber}"/>
  <rect x="20" y="10" width="40" height="30" rx="9" fill="${C.body}" stroke="${C.navy}" stroke-width="1.5"/>
  <rect x="25" y="15" width="30" height="19" rx="6" fill="${C.face}"/>
  <g class="pupils">
    ${eyes === 'happy'
      ? `<path d="M30 26 q3 -4 6 0 M44 26 q3 -4 6 0" stroke="${C.navy}" stroke-width="2" fill="none" stroke-linecap="round"/>`
      : `<ellipse class="eye" cx="33" cy="${eyes === 'up' ? 22 : eyes === 'down' ? 26 : 24}" rx="3" ry="3.5" fill="${C.navy}"/>
         <ellipse class="eye" cx="47" cy="${eyes === 'up' ? 22 : eyes === 'down' ? 26 : 24}" rx="3" ry="3.5" fill="${C.navy}"/>`}
  </g>
  <path d="M35 30 q5 3 10 0" stroke="${C.emerald}" stroke-width="1.8" fill="none" stroke-linecap="round"/>
  <rect x="26" y="41" width="28" height="19" rx="6" fill="${C.body}" stroke="${C.navy}" stroke-width="1.5"/>
  <circle cx="40" cy="50" r="3.5" fill="${C.emerald}" class="ant"/>
  <rect x="17" y="44" width="8" height="5" rx="2.5" fill="${C.body}"/>
  <rect x="55" y="44" width="8" height="5" rx="2.5" fill="${C.body}"/>
</g>
${PROPS[pose]}
</svg>`
}
