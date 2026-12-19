// Rebuild all gold-room and pin-parade frames with Node and sharp.
// Each row is one performer. A and D throw coins, B and C dance.
const sharp = require('sharp')
process.chdir(__dirname)

async function frame(sheet, rows, row, col, prefix, size, scale) {
  const { width, height } = await sheet.metadata()
  const left = Math.round(col * width / 4), top = Math.round(row * height / rows)
  const crop = {
    left, top,
    width: Math.round((col + 1) * width / 4) - left,
    height: Math.round((row + 1) * height / rows) - top
  }
  // Keep one scale per sheet so raised hands and thrown coins don't shrink the body.
  const { data, info } = await sheet.clone().extract(crop).resize(scale, scale, {fit:'fill'})
    .ensureAlpha().raw().toBuffer({resolveWithObject:true})
  const pixels = Buffer.alloc(size * size * 4)
  let sole = -1, minX = scale, maxX = -1
  for (let i = 0; i < info.width * info.height; i++) {
    const x = i % scale, y = Math.floor(i / scale)
    if (data[i * 4 + 3] < 118 || y < scale * .86) continue
    minX = Math.min(minX, x)
    maxX = Math.max(maxX, x)
    sole = Math.max(sole, y)
  }
  if (sole < 0) throw Error('Missing boots on ' + prefix + col)
  // build.py places grAb at (width/2, height-2). Align both boots to that
  // origin so an outstretched arm never slides the feet across the floor.
  const dx = Math.round((size - 1 - minX - maxX) / 2), dy = size - 3 - sole
  for (let i = 0; i < scale * scale; i++) {
    if (data[i * 4 + 3] < 118) continue
    const x = i % scale + dx, y = Math.floor(i / scale) + dy
    if (x < 0 || y < 0 || x >= size || y >= size) throw Error('Clipped ' + prefix + col)
    const j = (y * size + x) * 4
    data.copy(pixels, j, i * 4, i * 4 + 3)
    pixels[j + 3] = 255
  }
  await sharp(pixels, {raw:{width:size, height:size, channels:4}})
    .png({palette:true, colours:256, dither:0})
    .toFile('indexed/sprites/' + prefix + 'ABCD'[col] + '0.png')
}

async function main() {
  for (const [file, cast] of [['dancers', 'ABC'], ['vip_dancers', 'VW']]) {
    const sheet = sharp('ch2art/' + file + '.png')
    for (const [row, actor] of [...cast].entries()) {
      for (let col = 0; col < 4; col++) {
        await frame(sheet, cast.length, row, col, 'LMD' + actor, 192, 180)
        if (file === 'dancers') await frame(sheet, cast.length, row, col, 'C2D' + actor, 164, 160)
      }
    }
  }
}
main().catch(err => { console.error(err); process.exitCode = 1 })
