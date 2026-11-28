// Vera: synthetic demo image for ScamShield's "Try a practice example" (public/samples/demo-message.png).
// Uses only macOS built-in CoreGraphics, CoreText and ImageIO (no installs, no network).
// ALL CONTENT IS FICTIONAL: "Example Bank" is invented, 555-0142 is in the 555-0100..0199 range reserved
// for fictional use, and the only web address is under the reserved .test top-level domain (RFC 2606 / RFC 6761).
//
// Usage: swift tests/gen_demo_sample.swift <output.png>
//
// Design targets (checked below; the script exits with an error if one is missed):
//   - width < 400 px, so planPreprocessing() in public/js/extraction/index.js chooses a 3x enlarge;
//   - 0.5..99.5 percentile luminance range < 80, so it chooses CLAHE (contrast);
//   - 4x4 grid brightness spread <= 40, so it does NOT choose the adaptive threshold (keeps OCR input readable);
//   - every text line fits inside its bubble (no CoreText wrapping; lines are broken by hand).
// The measurement below re-implements measureImage() from public/js/extraction/index.js for this check only.
// It is not the app's code and its numbers are not test evidence.
import Foundation
import CoreGraphics
import CoreText
import ImageIO
import UniformTypeIdentifiers

guard CommandLine.arguments.count > 1 else {
    FileHandle.standardError.write("usage: swift tests/gen_demo_sample.swift <output.png>\n".data(using: .utf8)!)
    exit(2)
}
let outPath = CommandLine.arguments[1]

let W = 390, H = 844   // phone screen in points (a screenshot saved at 1x)

// Colors as 0..255 RGB. Everything sits between luminance ~150 and ~224 (a dim, washed-out screenshot).
typealias RGB = (Double, Double, Double)
let screenBg: RGB   = (204, 202, 199)
let headerBg: RGB   = (211, 209, 206)
let separator: RGB  = (188, 186, 183)
let bubble: RGB     = (224, 223, 221)
let ink: RGB        = (150, 150, 152)
let inkSoft: RGB    = (166, 165, 164)
let avatarBg: RGB   = (182, 181, 180)
let avatarFg: RGB   = (214, 213, 211)

func cg(_ c: RGB) -> CGColor { CGColor(red: c.0 / 255, green: c.1 / 255, blue: c.2 / 255, alpha: 1) }

let ctx = CGContext(data: nil, width: W, height: H, bitsPerComponent: 8, bytesPerRow: W * 4,
                    space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
ctx.setShouldSmoothFonts(false)   // grayscale antialiasing only, no subpixel color fringes
ctx.setShouldAntialias(true)

// Top-left coordinates for readability; CoreGraphics itself is bottom-left.
func flipY(_ y: Double, _ h: Double = 0) -> Double { Double(H) - y - h }
func fillRect(_ x: Double, _ y: Double, _ w: Double, _ h: Double, _ c: RGB) {
    ctx.setFillColor(cg(c)); ctx.fill(CGRect(x: x, y: flipY(y, h), width: w, height: h))
}
func fillRound(_ x: Double, _ y: Double, _ w: Double, _ h: Double, _ r: Double, _ c: RGB) {
    ctx.setFillColor(cg(c))
    ctx.addPath(CGPath(roundedRect: CGRect(x: x, y: flipY(y, h), width: w, height: h), cornerWidth: r, cornerHeight: r, transform: nil))
    ctx.fillPath()
}
func strokeRound(_ x: Double, _ y: Double, _ w: Double, _ h: Double, _ r: Double, _ c: RGB, _ lw: Double) {
    ctx.setStrokeColor(cg(c)); ctx.setLineWidth(lw)
    ctx.addPath(CGPath(roundedRect: CGRect(x: x, y: flipY(y, h), width: w, height: h), cornerWidth: r, cornerHeight: r, transform: nil))
    ctx.strokePath()
}
func makeLine(_ s: String, _ font: String, _ size: Double, _ c: RGB) -> CTLine {
    let f = CTFontCreateWithName(font as CFString, size, nil)
    let attrs: [CFString: Any] = [kCTFontAttributeName: f, kCTForegroundColorAttributeName: cg(c)]
    return CTLineCreateWithAttributedString(CFAttributedStringCreate(nil, s as CFString, attrs as CFDictionary)!)
}
func width(_ l: CTLine) -> Double { CTLineGetTypographicBounds(l, nil, nil, nil) }
/// Draw one line with its baseline at top-left y. align: 0 left at x, 1 centered on x, 2 right-aligned at x.
@discardableResult
func text(_ s: String, x: Double, baseline: Double, font: String = "Helvetica", size: Double, color: RGB = ink, align: Int = 0) -> Double {
    let l = makeLine(s, font, size, color)
    let w = width(l)
    let x0 = align == 1 ? x - w / 2 : align == 2 ? x - w : x
    ctx.textMatrix = .identity
    ctx.textPosition = CGPoint(x: x0, y: flipY(baseline))
    CTLineDraw(l, ctx)
    return w
}

// ---- Screen background, status bar, header ----
fillRect(0, 0, Double(W), Double(H), screenBg)
fillRect(0, 0, Double(W), 150, headerBg)
fillRect(0, 150, Double(W), 1, separator)
text("9:41", x: 30, baseline: 31, font: "Helvetica-Bold", size: 15)
// signal bars, battery (simple shapes)
for i in 0..<4 { fillRect(300 + Double(i) * 6, 26 - Double(i) * 3, 4, 6 + Double(i) * 3, ink) }
strokeRound(332, 19, 25, 12, 3, ink, 1.2)
fillRect(334.5, 21.5, 15, 7, ink)
fillRect(358.5, 23, 2, 4, ink)
// back chevron, avatar, sender
text("<", x: 14, baseline: 92, size: 28)
ctx.setFillColor(cg(avatarBg)); ctx.fillEllipse(in: CGRect(x: 171, y: flipY(58, 48), width: 48, height: 48))
ctx.setFillColor(cg(avatarFg)); ctx.fillEllipse(in: CGRect(x: 187, y: flipY(67, 16), width: 16, height: 16))
ctx.setFillColor(cg(avatarFg)); ctx.fillEllipse(in: CGRect(x: 179, y: flipY(86, 26), width: 32, height: 26))
fillRect(171, 106, 48, 4, headerBg) // trim the shoulders back to the circle edge (approximate)
ctx.setFillColor(cg(avatarBg))
text("555-0142", x: Double(W) / 2, baseline: 131, font: "Helvetica-Bold", size: 14, align: 1)

text("Text Message", x: Double(W) / 2, baseline: 180, size: 12, color: inkSoft, align: 1)
text("Today 9:38 AM", x: Double(W) / 2, baseline: 196, size: 12, color: inkSoft, align: 1)

// ---- Message bubbles (received, left side). Lines are broken by hand so nothing wraps. ----
let bodySize = 16.0
let lineH = 21.0
let padX = 13.0, padTop = 10.0, padBottom = 9.0
let bubbleX = 12.0
let maxBubbleW = 300.0
var problems: [String] = []

func bubbleAt(_ y: Double, _ lines: [String]) -> Double {
    let widths = lines.map { width(makeLine($0, "Helvetica", bodySize, ink)) }
    let inner = widths.max() ?? 0
    let bw = inner + padX * 2
    if bw > maxBubbleW { problems.append("bubble too wide (\(Int(bw)) > \(Int(maxBubbleW))): \(lines)") }
    let bh = padTop + Double(lines.count) * lineH + padBottom - 4
    fillRound(bubbleX, y, bw, bh, 17, bubble)
    for (i, s) in lines.enumerated() {
        text(s, x: bubbleX + padX, baseline: y + padTop + 13 + Double(i) * lineH, size: bodySize)
    }
    return y + bh
}

let bubble1 = [
    "Example Bank Security Team:",
    "we detected an unauthorized",
    "login attempt. Your account",
    "will be suspended today.",
]
let bubble2 = [
    "To keep access, reply with the",
    "verification code we just sent",
    "you. Act now, this link expires",
    "in 30 minutes:",
    "https://secure-login.example.test",
]
var y = bubbleAt(214, bubble1)
y = bubbleAt(y + 6, bubble2)
text("Delivered 9:38 AM", x: bubbleX + 4, baseline: y + 18, size: 11, color: inkSoft)

// ---- Input bar and a visible "practice example" label ----
fillRect(0, 752, Double(W), 1, separator)
strokeRound(52, 764, 326, 34, 17, separator, 1.2)
text("Text Message", x: 66, baseline: 786, size: 15, color: inkSoft)
ctx.setFillColor(cg(avatarBg)); ctx.fillEllipse(in: CGRect(x: 12, y: flipY(766, 30), width: 30, height: 30))
text("+", x: 27, baseline: 788, size: 22, color: headerBg, align: 1)
text("Practice example. All content is fictional.", x: Double(W) / 2, baseline: 826, size: 11, color: inkSoft, align: 1)

// ---- Measure exactly as measureImage() does (stride 1 here: 390*844 < 1e6 samples) ----
let px = ctx.data!.assumingMemoryBound(to: UInt8.self)
var hist = [Int](repeating: 0, count: 256)
var cellSum = [Double](repeating: 0, count: 16), cellN = [Int](repeating: 0, count: 16)
var n = 0
for yy in 0..<H {
    let gy = min(3, (yy * 4) / H)
    for xx in 0..<W {
        let i = (yy * W + xx) * 4
        let l = Int((0.299 * Double(px[i]) + 0.587 * Double(px[i + 1]) + 0.114 * Double(px[i + 2])).rounded())
        hist[l] += 1; n += 1
        let cell = gy * 4 + min(3, (xx * 4) / W)
        cellSum[cell] += Double(l); cellN[cell] += 1
    }
}
func pct(_ p: Double) -> Int { let t = Double(n) * p; var acc = 0; for v in 0..<256 { acc += hist[v]; if Double(acc) >= t { return v } }; return 255 }
let means = (0..<16).map { cellSum[$0] / Double(cellN[$0]) }
let range = pct(0.995) - pct(0.005)
let spread = Int((means.max()! - means.min()!).rounded())
if W >= 400 { problems.append("width \(W) is not below 400 (3x enlarge would not be chosen)") }
if range >= 80 { problems.append("contrast range \(range) is not below 80 (CLAHE would not be chosen)") }
if spread > 40 { problems.append("background spread \(spread) is above 40 (threshold would be chosen)") }

if !problems.isEmpty {
    FileHandle.standardError.write(("design check failed:\n" + problems.joined(separator: "\n") + "\n").data(using: .utf8)!)
    exit(1)
}

let img = ctx.makeImage()!
let dest = CGImageDestinationCreateWithURL(URL(fileURLWithPath: outPath) as CFURL, UTType.png.identifier as CFString, 1, nil)!
CGImageDestinationAddImage(dest, img, nil)
precondition(CGImageDestinationFinalize(dest))
print("wrote \(outPath) (\(W)x\(H))")
print("re-implemented measureImage: contrastRange=\(range) (p0.5=\(pct(0.005)), p99.5=\(pct(0.995))) backgroundSpread=\(spread)")
print("text lines:")
for s in bubble1 + bubble2 { print("  " + s) }
