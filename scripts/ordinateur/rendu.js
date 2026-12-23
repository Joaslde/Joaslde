// Ordinateur 3D de la bannière, rendu image par image sur fond transparent.
// Reprend le modèle du portfolio (dépôt portfolio-joas, ordinateur3d/source).
import * as THREE from "three"
import { creerOrdinateur } from "../../../portfolio-joas/ordinateur3d/source/ordinateur.js"
import logoJO from "../../../portfolio-joas/ordinateur3d/source/jo.png"
import modele from "../../../portfolio-joas/ordinateur3d/source/modele.bin"
import tables from "../../../portfolio-joas/ordinateur3d/source/lumiere.bin"

const { smoothstep, lerp } = THREE.MathUtils
const L = 960, H = 760, IPS = 24
const NB = 4, SEG = 84, TOUR = 72 // images par projet, puis fermeture, tour complet et réouverture
export const TOTAL = NB * SEG + TOUR
const ANGLES = [0.42, -0.3, 0.36, -0.34]
const doux = (x) => { x = Math.min(1, Math.max(0, x)); return x * x * x * (x * (x * 6 - 15) + 10) }

const charger = (src) => new Promise((ok, non) => { const i = new Image(); i.onload = () => ok(i); i.onerror = non; i.src = src })

const toile = document.createElement("canvas")
const rendu = new THREE.WebGLRenderer({ canvas: toile, antialias: true, alpha: true, preserveDrawingBuffer: true })
rendu.setSize(L * 2, H * 2, false)
rendu.toneMapping = THREE.ACESFilmicToneMapping
rendu.toneMappingExposure = 1.2
rendu.shadowMap.enabled = true
rendu.shadowMap.type = THREE.PCFShadowMap

const octets = new Uint16Array(tables.slice().buffer), n = 64 * 64 * 4
const [ta, tb] = [0, n].map((o) => {
  const t = new THREE.DataTexture(octets.subarray(o, o + n), 64, 64, THREE.RGBAFormat, THREE.HalfFloatType, THREE.UVMapping,
    THREE.ClampToEdgeWrapping, THREE.ClampToEdgeWrapping, THREE.LinearFilter, THREE.NearestFilter, 1)
  t.needsUpdate = true
  return t
})
Object.assign(THREE.UniformsLib, { LTC_HALF_1: ta, LTC_HALF_2: tb, LTC_FLOAT_1: ta, LTC_FLOAT_2: tb })

function studio() {
  const s = new THREE.Scene()
  s.background = new THREE.Color("#050506")
  for (const [l, h, x, y, z, c, f] of [
    [9, 4, 0, 9, -2, "#ffffff", 5], [2.2, 9, -9, 3, 2, "#e8eeff", 7], [1.4, 9, 9, 3, -1, "#ffffff", 6], [16, 5, 0, 6, -10, "#dfe4f2", 1.5],
    [12, 0.8, 0, 3, -9.5, "#ffffff", 5], [22, 9, 0, -8, 8, "#aab0c0", 2.6], [3, 4, 9, 1, -6, "#ff3c3c", 7], [1.6, 7, 8, 4, 7, "#ffffff", 3], [5, 4, -7, 5, 8, "#fff4ea", 1.4],
  ]) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(l, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(f), side: THREE.DoubleSide }))
    m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m)
  }
  return new THREE.PMREMGenerator(rendu).fromScene(s, 0.03).texture
}

const scene = new THREE.Scene()
const camera = new THREE.PerspectiveCamera(26, L / H, 1, 60)
const cle = new THREE.DirectionalLight("#ffffff", 1.7)
cle.position.set(-3.5, 7, 4); cle.castShadow = true
cle.shadow.mapSize.set(2048, 2048)
Object.assign(cle.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4, near: 1, far: 16 })
cle.shadow.radius = 5; cle.shadow.normalBias = 0.012
const contre = new THREE.DirectionalLight("#ff3c3c", 1.1)
contre.position.set(5, 2.5, -5)
// Ombre seule : la bannière garde sa grille et son halo
const sol = new THREE.Mesh(new THREE.PlaneGeometry(9, 9).rotateX(-Math.PI / 2), new THREE.ShadowMaterial({ opacity: 0.55 }))
sol.position.y = -0.021; sol.receiveShadow = true

const pc = creerOrdinateur(await charger(logoJO), modele)
pc.racine.position.z = 0.4
const pivot = new THREE.Group()
pivot.add(pc.racine)
scene.add(cle, contre, pivot, sol)
const env = studio()
scene.traverse((o) => { if (o.material?.isMeshStandardMaterial) o.material.envMap = env })

// Une texture par image affichée, libérée dès qu'elle ne sert plus
const cache = new Map()
async function texture(p, i) {
  const cle = `${p}/${String(Math.min(89, Math.max(1, i))).padStart(3, "0")}`
  if (!cache.has(cle)) {
    const t = new THREE.Texture(await charger(`/f/${cle}.jpg`))
    t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 16; t.needsUpdate = true
    cache.set(cle, t)
    if (cache.size > 6) { const [k, v] = cache.entries().next().value; v.dispose(); cache.delete(k) }
  }
  const t = cache.get(cle); cache.delete(cle); cache.set(cle, t)
  return t
}
const mini = document.createElement("canvas"); mini.width = 8; mini.height = 5
const cm = mini.getContext("2d", { willReadFrequently: true })
function moyenne(img) {
  cm.drawImage(img, 0, 0, 8, 5)
  const p = cm.getImageData(0, 0, 8, 5).data, s = [0, 0, 0]
  for (let i = 0; i < p.length; i += 4) for (let k = 0; k < 3; k++) s[k] += p[i + k]
  return new THREE.Color().setRGB(s[0] / 10200, s[1] / 10200, s[2] / 10200, THREE.SRGBColorSpace)
}

const sortie = document.createElement("canvas"); sortie.width = L; sortie.height = H
const cs = sortie.getContext("2d"); cs.imageSmoothingQuality = "high"

export async function image(i) {
  const tour = i >= NB * SEG
  const p = tour ? NB - 1 : Math.floor(i / SEG), k = tour ? SEG + i - NB * SEG : i - p * SEG
  const w = tour ? (i - NB * SEG) / TOUR : 0

  // Lacet : une pose par projet, puis un tour complet pour revenir à la première
  let lacet = ANGLES[p]
  if (tour) lacet = lerp(ANGLES[NB - 1], ANGLES[0] - 2 * Math.PI, doux(w))
  else if (p > 0) lacet = lerp(ANGLES[p - 1], ANGLES[p], doux((k + 6) / 34))
  if (!tour && p < NB - 1) lacet = lerp(lacet, ANGLES[p + 1], doux((k - SEG + 6) / 34))
  lacet += Math.sin((i / TOTAL) * Math.PI * 8) * 0.03
  pivot.rotation.y = lacet

  const ouvert = tour ? Math.max(1 - doux(w / 0.42), doux((w - 0.5) / 0.46)) : 1
  pc.ouvrir(ouvert)
  const allume = smoothstep(ouvert, 0.35, 0.8), retour = tour && w > 0.46

  const d = pc.dalle.uniforms
  const actuel = await texture(retour ? 0 : p, retour ? 1 : k + 1)
  const passage = p > 0 && !tour ? doux(k / 16) : 1
  const avant = passage < 1 ? await texture(p - 1, SEG + k + 1) : actuel
  d.a.value = avant; d.b.value = actuel; d.passage.value = passage; d.allume.value = allume
  const teinte = moyenne(avant.image).lerp(moyenne(actuel.image), passage)
  pc.vitre.envMapIntensity = 0.4 * (1 - 0.92 * allume * Math.min(1, (teinte.r + teinte.g + teinte.b) / 1.8))
  pc.lueur.color.copy(teinte); pc.lueur.intensity = allume * 3.4; pc.lettres.opacity = allume * 0.85

  const angle = 0.2 + (1 - ouvert) * 0.3, vise = lerp(0.35, 0.98, ouvert), recul = lerp(8.6, 8.9, ouvert)
  camera.position.set(0, vise + Math.sin(angle) * recul, Math.cos(angle) * recul)
  camera.lookAt(0, vise, 0)
  rendu.render(scene, camera)
  cs.clearRect(0, 0, L, H); cs.drawImage(toile, 0, 0, L, H)
  const b = await new Promise((ok) => sortie.toBlob(ok, "image/png"))
  await fetch(`/image/${String(i).padStart(4, "0")}.png`, { method: "POST", body: b })
}
window.image = image; window.TOTAL = TOTAL; window.IPS = IPS
