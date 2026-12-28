// Draw the blood-pdf README hero banner (light + dark) with Bediz.
// https://github.com/code-a-man/bediz
//
// Usage:
//   npm install --no-save @code-a-man/bediz
//   node scripts/draw_readme_banner.mjs [outDir]      # default: brand/
//
// Outputs readme-light.png and readme-dark.png (1600x460, transparent rounded
// corners). Tagline/meta use Inter 4.x (OFL, see brand/OFL-Inter.txt) — the
// script downloads the variable font once into the OS temp dir if missing.

import { existsSync } from 'node:fs'
import { mkdir, readFile, writeFile } from 'node:fs/promises'
import os from 'node:os'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { createCanvas, GlobalFonts, loadImage } from '@code-a-man/bediz'

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')
const OUT = path.resolve(process.argv[2] || path.join(ROOT, 'brand'))

const FONT_URL =
  'https://raw.githubusercontent.com/google/fonts/main/ofl/inter/Inter%5Bopsz%2Cwght%5D.ttf'
const FONT_PATH = process.env.INTER_FONT_PATH || path.join(os.tmpdir(), 'blood-pdf-Inter-var.ttf')

async function ensureFont() {
  if (!existsSync(FONT_PATH)) {
    const res = await fetch(FONT_URL)
    if (!res.ok) throw new Error(`Inter download failed: HTTP ${res.status}`)
    await writeFile(FONT_PATH, Buffer.from(await res.arrayBuffer()))
  }
  const registered = GlobalFonts.registerFromPath(FONT_PATH, 'Inter')
  if (!registered) throw new Error(`could not register ${FONT_PATH}`)
}

// ---------- canvas geometry ----------
const W = 1600
const H = 460
const RADIUS = 24

const THEMES = {
  light: {
    bgA: '#fdfaf4',
    bgB: '#f7eee3',
    deep: '#7a0c1f',
    red: '#c8102e',
    text: '#1b1215',
    border: 'rgba(27,18,21,0.10)',
    lockup: 'brand/logo.png',
    arrow: '#c8102e',
    meta: '#7b5960',
    metaSq: '#c8102e',
    arcs: ['rgba(200,16,46,0.30)', 'rgba(122,12,31,0.16)', 'rgba(27,18,21,0.10)'],
    sheetFront: '#ffffff',
    sheetFrontBorder: '#e7d5d9',
    sheetFrontInk: '#1b1215',
    sheetFrontSoft: 'rgba(27,18,21,0.28)',
    sheetFrontMid: 'rgba(27,18,21,0.55)',
    sheetFrontHair: '#e7d5d9',
    sheetFrontMeta: '#8a6a70',
    backLeft: '#7a0c1f',
    backLeftMark: 'rgba(251,246,238,0.82)',
    backRight: '#1b1215',
    backRightBorder: null,
    shadow: 'rgba(27,18,21,0.20)',
  },
  dark: {
    bgA: '#1b1215',
    bgB: '#2a0c14',
    deep: '#7a0c1f',
    red: '#e0112e',
    text: '#fbf6ee',
    border: 'rgba(255,255,255,0.10)',
    lockup: 'brand/logo-dark.png',
    arrow: '#ff5c74',
    meta: '#c99aa2',
    metaSq: '#ff5c74',
    arcs: ['rgba(224,17,46,0.42)', 'rgba(255,179,188,0.24)', 'rgba(251,246,238,0.10)'],
    sheetFront: '#fbf6ee',
    sheetFrontBorder: 'rgba(27,18,21,0.18)',
    sheetFrontInk: '#1b1215',
    sheetFrontSoft: 'rgba(27,18,21,0.28)',
    sheetFrontMid: 'rgba(27,18,21,0.55)',
    sheetFrontHair: 'rgba(27,18,21,0.14)',
    sheetFrontMeta: '#8a6a70',
    backLeft: '#7a0c1f',
    backLeftMark: 'rgba(251,246,238,0.82)',
    backRight: '#2e1f25',
    backRightBorder: 'rgba(255,255,255,0.12)',
    shadow: 'rgba(0,0,0,0.55)',
  },
}

// ---------- helpers ----------
function drawArcs(ctx, t) {
  const cx = W - 6
  const cy = H + 8
  const radii = [248, 304, 360, 416, 472, 528, 584, 640, 696, 752]
  ctx.save()
  ctx.lineWidth = 1.5
  radii.forEach((r, i) => {
    ctx.strokeStyle = t.arcs[i % t.arcs.length]
    ctx.beginPath()
    ctx.arc(cx, cy, r, 0, Math.PI * 2)
    ctx.stroke()
  })
  ctx.restore()
}

function drawTracked(ctx, text, x, y, tracking) {
  ctx.letterSpacing = `${tracking}px`
  ctx.fillText(text, x, y)
  const w = ctx.measureText(text).width
  ctx.letterSpacing = '0px'
  return w
}

// Brand drop (same silhouette as the mark's drop), scaled to height h with
// its top-left at (x, y).
function drawDrop(ctx, x, y, h, color) {
  const s = h / 66
  ctx.save()
  ctx.translate(x, y)
  ctx.scale(s, s)
  ctx.translate(-46, -50)
  ctx.beginPath()
  ctx.moveTo(68, 50)
  ctx.bezierCurveTo(68, 50, 46, 80, 46, 94)
  ctx.arc(68, 94, 22, Math.PI, 0, true)
  ctx.bezierCurveTo(90, 80, 68, 50, 68, 50)
  ctx.closePath()
  ctx.fillStyle = color
  ctx.fill()
  ctx.restore()
}

// ---------- document fan ----------
const SHEET_W = 264
const SHEET_H = 336
const PIVOT_X = 1290
const PIVOT_Y = 426

function sheetBody(ctx, fill, border, radius = 6) {
  ctx.beginPath()
  ctx.roundRect(-SHEET_W / 2, -SHEET_H, SHEET_W, SHEET_H, radius)
  ctx.fillStyle = fill
  ctx.fill()
  ctx.shadowColor = 'transparent'
  ctx.shadowBlur = 0
  ctx.shadowOffsetY = 0
  if (border) {
    ctx.strokeStyle = border
    ctx.lineWidth = 1
    ctx.stroke()
  }
}

function drawBackSheet(ctx, t, angle, fill, border, mark) {
  ctx.save()
  ctx.translate(PIVOT_X, PIVOT_Y + 2)
  ctx.rotate((angle * Math.PI) / 180)
  ctx.shadowColor = t.shadow
  ctx.shadowBlur = 26
  ctx.shadowOffsetY = 12
  sheetBody(ctx, fill, border)
  if (mark) drawDrop(ctx, -SHEET_W / 2 + 26, -SHEET_H + 30, 30, mark)
  ctx.restore()
}

function drawFrontSheet(ctx, t) {
  ctx.save()
  ctx.translate(PIVOT_X, PIVOT_Y)
  ctx.rotate((0.6 * Math.PI) / 180)
  ctx.shadowColor = t.shadow
  ctx.shadowBlur = 46
  ctx.shadowOffsetY = 22
  sheetBody(ctx, t.sheetFront, t.sheetFrontBorder)

  const top = -SHEET_H
  const L = -SHEET_W / 2 + 26
  const R = SHEET_W / 2 - 26
  const innerW = R - L

  // eyebrow
  ctx.fillStyle = t.red
  ctx.fillRect(L, top + 25, 9, 9)
  ctx.fillStyle = t.sheetFrontInk
  ctx.font = '700 10px Inter'
  ctx.textBaseline = 'alphabetic'
  drawTracked(ctx, 'QUARTERLY REPORT', L + 18, top + 34.5, 1.7)

  // hairline
  ctx.fillStyle = t.sheetFrontHair
  ctx.fillRect(L, top + 48, innerW, 1)

  // serif title
  ctx.fillStyle = t.sheetFrontInk
  ctx.font = 'bold 35px Georgia'
  ctx.fillText('Quarterly', L - 1, top + 95)
  ctx.fillText('Report', L - 1, top + 133)

  // accent rule
  ctx.fillStyle = t.red
  ctx.fillRect(L, top + 151, 46, 4)

  // bar chart
  const bars = [24, 38, 30, 52, 44, 66]
  const bw = 21
  const gap = (innerW - bars.length * bw) / (bars.length - 1)
  const base = top + 226
  bars.forEach((h, i) => {
    ctx.fillStyle = i === bars.length - 1 ? t.red : t.sheetFrontInk
    const bx = L + i * (bw + gap)
    ctx.beginPath()
    ctx.roundRect(bx, base - h, bw, h, [2, 2, 0, 0])
    ctx.fill()
  })
  ctx.fillStyle = t.sheetFrontHair
  ctx.fillRect(L, base + 3, innerW, 1)

  // table rows
  const rows = [
    [112, 26],
    [86, 36],
    [124, 22],
  ]
  rows.forEach(([lw, rw], i) => {
    const y = top + 249 + i * 16
    ctx.fillStyle = t.sheetFrontSoft
    ctx.beginPath()
    ctx.roundRect(L, y, lw, 5, 2.5)
    ctx.fill()
    ctx.fillStyle = t.sheetFrontMid
    ctx.beginPath()
    ctx.roundRect(R - rw, y, rw, 5, 2.5)
    ctx.fill()
  })

  // footer
  ctx.fillStyle = t.sheetFrontHair
  ctx.fillRect(L, top + 302, innerW, 1)
  ctx.fillStyle = t.sheetFrontMeta
  ctx.font = '700 8px Inter'
  drawTracked(ctx, 'BLOOD-PDF', L, top + 318, 1.2)
  ctx.font = '600 8.5px Inter'
  ctx.textAlign = 'right'
  ctx.fillText('01', R, top + 318)
  ctx.textAlign = 'left'
  ctx.restore()
}

function drawFan(ctx, t) {
  drawBackSheet(ctx, t, -12.5, t.backLeft, null, t.backLeftMark)
  drawBackSheet(ctx, t, 12.5, t.backRight, t.backRightBorder, null)
  drawFrontSheet(ctx, t)
}

// ---------- banner ----------
async function drawBanner(themeName, lockups) {
  const t = THEMES[themeName]
  const canvas = createCanvas(W, H)
  const ctx = canvas.getContext('2d')
  ctx.imageSmoothingEnabled = true
  ctx.imageSmoothingQuality = 'high'

  // rounded clip + paper gradient
  ctx.save()
  ctx.beginPath()
  ctx.roundRect(0, 0, W, H, RADIUS)
  ctx.clip()

  const bg = ctx.createLinearGradient(0, 0, W, H)
  bg.addColorStop(0, t.bgA)
  bg.addColorStop(1, t.bgB)
  ctx.fillStyle = bg
  ctx.fillRect(0, 0, W, H)

  drawArcs(ctx, t)

  // ---- left editorial block ----
  const lockup = lockups[themeName]
  const lw = 660
  const lh = (lw * lockup.height) / lockup.width
  const lx = 96 - (14 / 661.5) * lw
  const ly = 74 - (14 / 138) * lh
  ctx.drawImage(lockup, lx, ly, lw, lh)

  // accent rule
  ctx.fillStyle = t.red
  ctx.fillRect(96, 226, 72, 5)

  // tagline (two lines)
  ctx.textBaseline = 'alphabetic'
  ctx.fillStyle = t.text
  ctx.font = '600 42px Inter'
  ctx.fillText('HTML templates + JSON data', 96, 288)

  ctx.fillStyle = t.arrow
  ctx.fillText('→', 96, 342)
  const arrowW = ctx.measureText('→').width
  ctx.fillStyle = t.text
  ctx.fillText('print-ready PDF', 96 + arrowW + 11, 343)

  // meta strip
  ctx.font = '700 17px Inter'
  ctx.fillStyle = t.meta
  const metaItems = ['13 TEMPLATES', '7 PAPER CLASSES', 'ONE COMMAND']
  let mx = 96
  const metaY = 399
  metaItems.forEach((item, i) => {
    if (i > 0) {
      ctx.fillStyle = t.metaSq
      ctx.fillRect(mx + 4, metaY - 9, 7, 7)
      mx += 26
      ctx.fillStyle = t.meta
      ctx.font = '700 17px Inter'
    }
    mx += drawTracked(ctx, item, mx, metaY, 2.3)
    mx += 2
  })

  // ---- right document fan ----
  drawFan(ctx, t)

  ctx.restore()

  // inner hairline border
  ctx.save()
  ctx.beginPath()
  ctx.roundRect(0.75, 0.75, W - 1.5, H - 1.5, RADIUS - 0.5)
  ctx.strokeStyle = t.border
  ctx.lineWidth = 1.5
  ctx.stroke()
  ctx.restore()

  return canvas
}

await ensureFont()
await mkdir(OUT, { recursive: true })
const lockups = {
  light: await loadImage(await readFile(path.join(ROOT, 'brand/logo.png'))),
  dark: await loadImage(await readFile(path.join(ROOT, 'brand/logo-dark.png'))),
}
for (const theme of ['light', 'dark']) {
  const png = await (await drawBanner(theme, lockups)).encode('png')
  const out = path.join(OUT, `readme-${theme}.png`)
  await writeFile(out, png)
  console.log(`wrote ${out} (${W}x${H}, ${png.length} bytes)`)
}
