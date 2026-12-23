// Filme l'ordinateur 3D : node filmer.cjs <dossier de travail> [images séparées par des virgules]
// Le dossier de travail contient f/<0 à 3>/001.jpg à 089.jpg (sites filmés) et rendu.bundle.js.
const http = require("http"), fs = require("fs"), path = require("path")
const { chromium } = require(process.env.PLAYWRIGHT || "playwright-core")
const [, , D, choix] = process.argv
const M = { ".js": "text/javascript", ".jpg": "image/jpeg", ".html": "text/html" }
fs.mkdirSync(D + "/o", { recursive: true })
const srv = http.createServer((q, r) => {
  const u = q.url.split("?")[0]
  if (q.method === "POST") return q.pipe(fs.createWriteStream(path.join(D, "o", path.basename(u)))).on("finish", () => r.end())
  if (u === "/") return r.writeHead(200, { "content-type": "text/html" }).end('<script type="module" src="/rendu.bundle.js"></script>')
  const f = path.join(D, u)
  if (!fs.existsSync(f)) return r.writeHead(404).end()
  r.writeHead(200, { "content-type": M[path.extname(f)] || "application/octet-stream" }); fs.createReadStream(f).pipe(r)
}).listen(0, "127.0.0.1", async () => {
  const nav = await chromium.launch({ executablePath: process.env.CHROME, args: ["--use-angle=d3d11", "--ignore-gpu-blocklist"] })
  const p = await nav.newPage()
  p.on("pageerror", (e) => console.log("erreur", e.message)); p.on("console", (m) => m.type() === "error" && console.log(m.text()))
  await p.goto(`http://127.0.0.1:${srv.address().port}/`)
  await p.waitForFunction(() => window.image)
  const total = await p.evaluate(() => TOTAL), t = Date.now()
  const liste = choix ? choix.split(",").map(Number) : [...Array(total).keys()].filter((i) => !fs.existsSync(`${D}/o/${String(i).padStart(4, "0")}.png`))
  for (const i of liste) await p.evaluate((i) => image(i), i)
  console.log(liste.length, "images sur", total, ((Date.now() - t) / 1000).toFixed(1) + " s")
  await nav.close(); srv.close()
})
