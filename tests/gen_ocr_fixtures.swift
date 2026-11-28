// Forge: synthetic OCR fixtures for tests/ocr_local_smoke.py. Uses the macOS built-in CoreGraphics, CoreText,
// CoreImage and ImageIO (no installs). All content is fictional; domains are .test only.
// Usage: swift tests/gen_ocr_fixtures.swift <output-dir>
// Writes <output-dir>/*.png and <output-dir>/manifest.json (expected text per fixture; the harness reads it).
import Foundation
import CoreGraphics
import CoreText
import CoreImage
import ImageIO
import UniformTypeIdentifiers

let outDir = CommandLine.arguments.count > 1 ? CommandLine.arguments[1] : "."
try? FileManager.default.createDirectory(atPath: outDir, withIntermediateDirectories: true)

func makeContext(_ w: Int, _ h: Int) -> CGContext {
    let cs = CGColorSpaceCreateDeviceRGB()
    let ctx = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4, space: cs,
                        bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    return ctx
}

func fill(_ ctx: CGContext, _ g: CGFloat, _ w: Int, _ h: Int) {
    ctx.setFillColor(CGColor(red: g, green: g, blue: g, alpha: 1))
    ctx.fill(CGRect(x: 0, y: 0, width: w, height: h))
}

func drawText(_ ctx: CGContext, _ text: String, size: CGFloat, gray: CGFloat, rect: CGRect) {
    let font = CTFontCreateWithName("Helvetica" as CFString, size, nil)
    let color = CGColor(red: gray, green: gray, blue: gray, alpha: 1)
    let attrs: [CFString: Any] = [kCTFontAttributeName: font, kCTForegroundColorAttributeName: color]
    let astr = CFAttributedStringCreate(nil, text as CFString, attrs as CFDictionary)!
    let fs = CTFramesetterCreateWithAttributedString(astr)
    let path = CGPath(rect: rect, transform: nil)
    let frame = CTFramesetterCreateFrame(fs, CFRangeMake(0, CFAttributedStringGetLength(astr)), path, nil)
    CTFrameDraw(frame, ctx)
}

func writePNG(_ ctx: CGContext, _ name: String) {
    let img = ctx.makeImage()!
    let url = URL(fileURLWithPath: outDir).appendingPathComponent(name) as CFURL
    let dest = CGImageDestinationCreateWithURL(url, UTType.png.identifier as CFString, 1, nil)!
    CGImageDestinationAddImage(dest, img, nil)
    precondition(CGImageDestinationFinalize(dest))
}

// Deterministic generator (LCG) so the noisy fixture is reproducible.
var seed: UInt64 = 20261122
func rnd() -> Double {
    seed = seed &* 6364136223846793005 &+ 1442695040888963407
    return Double(seed >> 11) / Double(1 << 53)
}

let sms = "URGENT: Your account at Example Bank is locked. Verify at https://example.test/login within 24 hours"
let para = "The community garden meeting has moved to Thursday evening. Please bring your own gloves and a reusable water bottle. Parking is available behind the library, and the side gate will be open from six o'clock until eight."
let qrtext = "Scan this code to confirm your parcel delivery at Example Post."

var manifest: [[String: Any]] = []
func add(_ file: String, _ w: Int, _ h: Int, _ expected: String, _ note: String, qr: String? = nil) {
    var m: [String: Any] = ["file": file, "width": w, "height": h, "expected_text": expected, "note": note]
    if let q = qr { m["qr_payload"] = q }
    manifest.append(m)
}

// 1. main fake bank SMS, black on white
do {
    let w = 1080, h = 420
    let c = makeContext(w, h); fill(c, 1.0, w, h)
    drawText(c, sms, size: 44, gray: 0.0, rect: CGRect(x: 60, y: 40, width: w - 120, height: h - 80))
    writePNG(c, "sms_main.png"); add("sms_main.png", w, h, sms, "fake bank SMS, Helvetica 44pt, black on white")
}
// 2. plain paragraph
do {
    let w = 1080, h = 620
    let c = makeContext(w, h); fill(c, 1.0, w, h)
    drawText(c, para, size: 36, gray: 0.05, rect: CGRect(x: 60, y: 40, width: w - 120, height: h - 80))
    writePNG(c, "paragraph.png"); add("paragraph.png", w, h, para, "plain paragraph, Helvetica 36pt, near-black on white")
}
// 3. low contrast version of the SMS (text 0.62 gray on 0.72 gray)
do {
    let w = 1080, h = 420
    let c = makeContext(w, h); fill(c, 0.72, w, h)
    drawText(c, sms, size: 44, gray: 0.62, rect: CGRect(x: 60, y: 40, width: w - 120, height: h - 80))
    writePNG(c, "lowcontrast.png"); add("lowcontrast.png", w, h, sms, "same SMS, text gray 0.62 on gray 0.72 (low contrast)")
}
// 4. noisy version: each pixel blended 50/50 with uniform random gray
do {
    let w = 1080, h = 420
    let c = makeContext(w, h); fill(c, 1.0, w, h)
    drawText(c, sms, size: 44, gray: 0.0, rect: CGRect(x: 60, y: 40, width: w - 120, height: h - 80))
    let p = c.data!.assumingMemoryBound(to: UInt8.self)
    for i in 0..<(w * h) {
        let n = rnd() * 255.0
        for k in 0..<3 {
            let v = Double(p[i * 4 + k]) * 0.5 + n * 0.5
            p[i * 4 + k] = UInt8(max(0, min(255, v)))
        }
    }
    writePNG(c, "noisy.png"); add("noisy.png", w, h, sms, "same SMS, every pixel blended 50/50 with seeded random gray noise")
}
// 5. tiny text
do {
    let w = 1080, h = 200
    let c = makeContext(w, h); fill(c, 1.0, w, h)
    drawText(c, sms, size: 13, gray: 0.0, rect: CGRect(x: 40, y: 40, width: w - 80, height: h - 80))
    writePNG(c, "tiny.png"); add("tiny.png", w, h, sms, "same SMS, Helvetica 13pt in a 1080 px wide image")
}
// 6. blank
do {
    let w = 800, h = 400
    let c = makeContext(w, h); fill(c, 1.0, w, h)
    writePNG(c, "blank.png"); add("blank.png", w, h, "", "blank white image")
}
// 7. QR code plus text
do {
    let payload = "https://example.test/parcel"
    let w = 1080, h = 760
    let c = makeContext(w, h); fill(c, 1.0, w, h)
    drawText(c, qrtext, size: 40, gray: 0.0, rect: CGRect(x: 60, y: h - 200, width: w - 120, height: 150))
    let f = CIFilter(name: "CIQRCodeGenerator")!
    f.setValue(payload.data(using: .utf8)!, forKey: "inputMessage")
    f.setValue("M", forKey: "inputCorrectionLevel")
    let ci = f.outputImage!.transformed(by: CGAffineTransform(scaleX: 12, y: 12))
    let ctxCI = CIContext(options: [.useSoftwareRenderer: true])
    let qrImg = ctxCI.createCGImage(ci, from: ci.extent)!
    let qw = qrImg.width, qh = qrImg.height
    c.interpolationQuality = .none
    // white quiet zone around the code
    c.setFillColor(CGColor(red: 1, green: 1, blue: 1, alpha: 1))
    c.fill(CGRect(x: 60, y: 40, width: qw + 96, height: qh + 96))
    c.draw(qrImg, in: CGRect(x: 60 + 48, y: 40 + 48, width: qw, height: qh))
    writePNG(c, "qr_text.png"); add("qr_text.png", w, h, qrtext, "text line plus a QR code below it", qr: payload)
}

let data = try JSONSerialization.data(withJSONObject: ["generator": "tests/gen_ocr_fixtures.swift (CoreGraphics/CoreText/CIQRCodeGenerator)", "items": manifest],
                                      options: [.prettyPrinted, .sortedKeys])
try data.write(to: URL(fileURLWithPath: outDir).appendingPathComponent("manifest.json"))
print("wrote \(manifest.count) fixtures to \(outDir)")
