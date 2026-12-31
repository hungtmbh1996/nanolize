// Gom trang web vào dist/: trang chủ, hai cảnh 3D và bản Three.js đi kèm (không phụ thuộc CDN)
import { cpSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
const SCENES = { 'rung-thong': '02-rung-thong-tuyet-roi', 'dao-noi': '03-dao-noi-giua-troi' }
rmSync('dist', { recursive: true, force: true })
cpSync('web', 'dist', { recursive: true })
mkdirSync('dist/three/controls', { recursive: true })
for (const f of ['three.module.js', 'three.core.js']) cpSync(`node_modules/three/build/${f}`, `dist/three/${f}`)
cpSync('node_modules/three/examples/jsm/controls/OrbitControls.js', 'dist/three/controls/OrbitControls.js')
for (const [to, from] of Object.entries(SCENES)) {
  const src = readFileSync(`${from}/index.html`, 'utf8')
  const out = src.replace(/https:\/\/cdn\.jsdelivr\.net\/npm\/three@[\d.]+\/build\/three\.module\.js/, '/three/three.module.js').replace(/https:\/\/cdn\.jsdelivr\.net\/npm\/three@[\d.]+\/examples\/jsm\//, '/three/')
  if (out.includes('cdn.jsdelivr')) throw Error(`${from}: còn link CDN chưa thay`)
  mkdirSync(`dist/${to}`); writeFileSync(`dist/${to}/index.html`, out)
}
