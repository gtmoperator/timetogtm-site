// Makes the favicon set: red "GTM" in Futura Bold. Run: swift make_favicon.swift Futura-Bold <outdir>, then copy into docs/assets (favicon.ico is packed from the 16/32/48 PNGs).
import Foundation
import CoreText
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers

let args = CommandLine.arguments
let fontName = args[1]; let outDir = args[2]
let red = CGColor(red: 0xe3/255.0, green: 0x14/255.0, blue: 0x1c/255.0, alpha: 1)
let font = CTFontCreateWithName(fontName as CFString, 100, nil)
let attr = NSAttributedString(string: "GTM", attributes: [kCTFontAttributeName as NSAttributedString.Key: font, kCTKernAttributeName as NSAttributedString.Key: -2])
let line = CTLineCreateWithAttributedString(attr)
let runs = CTLineGetGlyphRuns(line) as! [CTRun]
let path = CGMutablePath()
for run in runs {
  let n = CTRunGetGlyphCount(run)
  var glyphs = [CGGlyph](repeating: 0, count: n); var pos = [CGPoint](repeating: .zero, count: n)
  CTRunGetGlyphs(run, CFRange(location: 0, length: n), &glyphs); CTRunGetPositions(run, CFRange(location: 0, length: n), &pos)
  for i in 0..<n { if let g = CTFontCreatePathForGlyph(font, glyphs[i], nil) { path.addPath(g, transform: CGAffineTransform(translationX: pos[i].x, y: pos[i].y)) } }
}
let bb = path.boundingBoxOfPath
// fit into 64x64 box with padding
let pad: CGFloat = 5
let scale = (64 - 2*pad) / bb.width
let h = bb.height * scale
let ty = (64 - h)/2
// SVG coords: y down. transform: x' = (x-bb.minX)*s+pad ; y' = 64 - ((y-bb.minY)*s+ty)
var t = CGAffineTransform(a: scale, b: 0, c: 0, d: -scale, tx: pad - bb.minX*scale, ty: 64 - ty + bb.minY*scale)
let svgPath = path.copy(using: &t)!
var d = ""
svgPath.applyWithBlock { el in
  let p = el.pointee.points; let f = { (q: CGPoint) in String(format: "%.2f %.2f", q.x, q.y) }
  switch el.pointee.type {
  case .moveToPoint: d += "M" + f(p[0])
  case .addLineToPoint: d += "L" + f(p[0])
  case .addQuadCurveToPoint: d += "Q" + f(p[0]) + " " + f(p[1])
  case .addCurveToPoint: d += "C" + f(p[0]) + " " + f(p[1]) + " " + f(p[2])
  case .closeSubpath: d += "Z"
  @unknown default: break }
}
let svg = "<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 64 64\"><rect width=\"64\" height=\"64\" rx=\"12\" fill=\"#fff\"/><path fill=\"#e3141c\" d=\"\(d)\"/></svg>\n"
try! svg.write(toFile: outDir + "/favicon.svg", atomically: true, encoding: .utf8)

func png(_ size: Int, _ name: String, rounded: Bool) {
  let cs = CGColorSpaceCreateDeviceRGB()
  let ctx = CGContext(data: nil, width: size, height: size, bitsPerComponent: 8, bytesPerRow: 0, space: cs, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
  let k = CGFloat(size)/64
  ctx.scaleBy(x: k, y: k)
  ctx.setFillColor(CGColor(red: 1, green: 1, blue: 1, alpha: 1))
  if rounded { ctx.addPath(CGPath(roundedRect: CGRect(x: 0, y: 0, width: 64, height: 64), cornerWidth: 12, cornerHeight: 12, transform: nil)); ctx.fillPath() } else { ctx.fill(CGRect(x: 0, y: 0, width: 64, height: 64)) }
  // CG is y-up; build y-up transform
  var t2 = CGAffineTransform(a: scale, b: 0, c: 0, d: scale, tx: pad - bb.minX*scale, ty: ty - bb.minY*scale)
  ctx.addPath(path.copy(using: &t2)!); ctx.setFillColor(red); ctx.fillPath()
  let img = ctx.makeImage()!
  let dest = CGImageDestinationCreateWithURL(URL(fileURLWithPath: outDir + "/" + name) as CFURL, UTType.png.identifier as CFString, 1, nil)!
  CGImageDestinationAddImage(dest, img, nil); CGImageDestinationFinalize(dest)
}
png(16, "favicon-16.png", rounded: true); png(32, "favicon-32.png", rounded: true); png(48, "favicon.png", rounded: true)
png(96, "favicon-96.png", rounded: true); png(192, "icon-192.png", rounded: true); png(180, "apple-touch-icon.png", rounded: false)
png(256, "preview-256.png", rounded: true)
print("ok", fontName)
