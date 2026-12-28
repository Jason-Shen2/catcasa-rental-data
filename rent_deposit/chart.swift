import CoreGraphics
import CoreText
import Foundation
import ImageIO
import UniformTypeIdentifiers

let width = 1200
let height = 630
let colorSpace = CGColorSpace(name: CGColorSpace.sRGB)!

func color(_ rgb: UInt32) -> CGColor {
    let red = CGFloat((rgb >> 16) & 0xff) / 255
    let green = CGFloat((rgb >> 8) & 0xff) / 255
    let blue = CGFloat(rgb & 0xff) / 255
    return CGColor(colorSpace: colorSpace, components: [red, green, blue, 1])!
}

let pine = color(0x073f36)
let mint = color(0xabeac5)
let cream = color(0xfbfaf5)
let muted = color(0xcfe6da)
let yellow = color(0xffcc84)
let rust = color(0xa8421e)
let jade = color(0x006b56)
let divider = color(0xa3beb8)

enum Weight: String {
    case regular = "Regular"
    case demi = "DemiBold"
    case bold = "Bold"
    case heavy = "Heavy"
}

struct Canvas {
    let locale: Int
    let context = CGContext(
        data: nil, width: width, height: height, bitsPerComponent: 8, bytesPerRow: width * 4,
        space: colorSpace, bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue
    )!

    func box(_ x: CGFloat, _ y: CGFloat, _ w: CGFloat, _ h: CGFloat, _ fill: CGColor, radius: CGFloat = 0) {
        let frame = CGRect(x: x, y: CGFloat(height) - y - h, width: w, height: h)
        context.setFillColor(fill)
        if radius > 0 {
            context.addPath(CGPath(roundedRect: frame, cornerWidth: radius, cornerHeight: radius, transform: nil))
            context.fillPath()
        } else {
            context.fill(frame)
        }
    }

    func stroke(_ vertices: [CGPoint], _ tint: CGColor, width: CGFloat = 2) {
        context.setLineWidth(width)
        context.setStrokeColor(tint)
        context.setLineJoin(.round)
        context.setLineCap(.round)
        context.beginPath()
        for (index, vertex) in vertices.enumerated() {
            let point = CGPoint(x: vertex.x, y: CGFloat(height) - vertex.y)
            if index == 0 { context.move(to: point) } else { context.addLine(to: point) }
        }
        context.strokePath()
    }

    func text(
        _ value: String, from left: CGFloat, to right: CGFloat, baseline: CGFloat, size: CGFloat,
        _ weight: Weight, _ tint: CGColor, rightAligned: Bool = false, tracking: CGFloat = 0
    ) {
        let cjk = value.unicodeScalars.contains { $0.value >= 0x3000 }
        let family: String
        if !cjk { family = "AvenirNext-\(weight.rawValue)" }
        else if locale==8 { family = weight == .regular ? "HiraginoSans-W3" : "HiraginoSans-W6" }
        else { family = weight == .regular ? "PingFangSC-Regular" : "PingFangSC-Semibold" }
        let initial = CTFontCreateWithName(family as CFString,size,nil)
        let sample = CTLineCreateWithAttributedString(NSAttributedString(string:value,attributes:[
            NSAttributedString.Key(kCTFontAttributeName as String):initial
        ]))
        let extent = CGFloat(CTLineGetTypographicBounds(sample,nil,nil,nil))
        let actual = min(size, size*(right-left-2)/max(1,extent))
        precondition(actual >= 18, "Text too small: \(value)")
        let font = CTFontCreateWithName(family as CFString, actual, nil)
        let attributes: [NSAttributedString.Key: Any] = [
            NSAttributedString.Key(kCTFontAttributeName as String): font,
            NSAttributedString.Key(kCTForegroundColorAttributeName as String): tint,
            NSAttributedString.Key(kCTKernAttributeName as String): tracking,
        ]
        let line = CTLineCreateWithAttributedString(NSAttributedString(string: value, attributes: attributes))
        var ascent: CGFloat = 0
        var descent: CGFloat = 0
        let measuredWidth = CGFloat(CTLineGetTypographicBounds(line, &ascent, &descent, nil))
        precondition(measuredWidth <= right - left, "Text does not fit: \(value) (\(measuredWidth) pt)")
        precondition(left >= 0 && right <= CGFloat(width) && baseline - ascent >= 0 && baseline + descent <= CGFloat(height))
        context.textPosition = CGPoint(x: rightAligned ? right - measuredWidth : left, y: CGFloat(height) - baseline)
        CTLineDraw(line, context)
    }

    func png() throws -> Data {
        let data = NSMutableData()
        let destination = CGImageDestinationCreateWithData(data, UTType.png.identifier as CFString, 1, nil)!
        CGImageDestinationAddImage(destination, context.makeImage()!, nil)
        guard CGImageDestinationFinalize(destination) else { throw CocoaError(.fileWriteUnknown) }
        return data as Data
    }
}


// The length of both bars is measured against the same matched set of ads.
struct Example: Decodable {
    let slug, label, place, first, second, note: String
    let a, b, n: Int
}

let directory=URL(fileURLWithPath:CommandLine.arguments[1])
let data=try JSONDecoder().decode([Example].self,from:FileHandle.standardInput.readDataToEndOfFile())
precondition(data.count==9)
for (index, entry) in data.enumerated() {
    let c=Canvas(locale:index)
    precondition(entry.n-entry.a>=10 && entry.a-entry.b>=10 && entry.b>=10)
    c.box(0,0,1200,630,cream)
    c.box(0,0,1200,188,pine)
    c.text("CatCasa",from:57,to:217,baseline:65,size:35,.bold,mint)
    c.text(" / ",from:226,to:270,baseline:63,size:29,.demi,muted)
    c.text(entry.label,from:275,to:832,baseline:63,size:29,.demi,cream)
    c.text("28 · 12 · 2026   UTC",from:848,to:1145,baseline:62,size:24,.demi,mint,rightAligned:true)
    c.text(entry.place,from:54,to:1141,baseline:143,size:64,.bold,cream)
    c.text(entry.first,from:59,to:902,baseline:267,size:33,.demi,pine)
    c.text(String(entry.a),from:917,to:1143,baseline:269,size:51,.bold,jade,rightAligned:true)
    c.text(entry.second,from:59,to:902,baseline:404,size:33,.demi,pine)
    c.text(String(entry.b),from:917,to:1143,baseline:406,size:51,.bold,rust,rightAligned:true)
    let first=CGFloat(entry.a)/CGFloat(entry.n)
    let second=CGFloat(entry.b)/CGFloat(entry.n)
    for y: CGFloat in [294,431] { c.box(58,y,1084,48,color(0xdce5dd),radius:6) }
    c.box(58,294,1084*first,48,jade,radius:6)
    c.box(58,431,1084*second,48,rust,radius:6)
    c.box(58,527,1084,1,divider)
    c.text(entry.note,from:59,to:966,baseline:585,size:25,.demi,pine)
    c.text("n = "+String(entry.n),from:985,to:1142,baseline:585,size:25,.bold,pine,rightAligned:true)
    try c.png().write(to:directory.appendingPathComponent("limits-"+entry.slug+".png"))
}
