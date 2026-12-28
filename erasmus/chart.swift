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
        else if locale==9 { family = weight == .regular ? "AppleSDGothicNeo-Regular" : "AppleSDGothicNeo-Bold" }
        else if locale==2 { family = weight == .regular ? "PingFangTC-Regular" : "PingFangTC-Semibold" }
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


// Fixed rental-cost examples for Open Graph. Each bar splits the same five payments.
struct Case: Decodable {
    let slug,title,caseName,unit,cost,total,rate,formula,aid,grant,n,label,gap,hint:String
    let covered:Double
}
let folder = URL(fileURLWithPath: CommandLine.arguments[1])
let values = try JSONDecoder().decode([Case].self, from: FileHandle.standardInput.readDataToEndOfFile())
precondition(values.count==8)
for (index,v) in values.enumerated(){
    let canvas=Canvas(locale:index)
    canvas.box(0,0,1200,630,cream)
    canvas.box(0,0,1200,182,pine)
    canvas.text("CatCasa",from:58,to:227,baseline:63,size:34,.bold,mint)
    canvas.text("Erasmus+  2026/27",from:253,to:586,baseline:62,size:28,.demi,cream)
    canvas.text(v.caseName,from:617,to:1140,baseline:62,size:28,.demi,yellow,rightAligned:true)
    canvas.text(v.title,from:55,to:1144,baseline:143,size:59,.bold,cream)
    canvas.text(v.total,from:56,to:377,baseline:242,size:29,.demi,pine)
    canvas.text(v.aid,from:418,to:791,baseline:242,size:29,.demi,jade)
    canvas.text(v.label,from:850,to:1143,baseline:242,size:29,.demi,rust)
    canvas.text(v.cost,from:55,to:364,baseline:320,size:57,.bold,pine)
    canvas.text("−",from:366,to:409,baseline:315,size:49,.demi,pine)
    canvas.text(v.grant,from:417,to:761,baseline:320,size:57,.bold,jade)
    canvas.text("=",from:785,to:836,baseline:313,size:47,.demi,pine)
    canvas.text(v.gap,from:847,to:1144,baseline:320,size:57,.bold,rust)
    canvas.text(v.formula,from:58,to:394,baseline:369,size:26,.demi,pine)
    canvas.text(v.rate,from:419,to:810,baseline:369,size:26,.demi,jade)
    precondition(v.covered>0 && v.covered<1)
    let bar=CGFloat(1084*v.covered)
    canvas.box(58,409,1084,52,rust)
    canvas.box(58,409,bar,52,jade)
    for j in 1..<5 {canvas.box(56+CGFloat(j)*216.8,409,4,52,cream)}
    canvas.box(58,490,16,16,jade,radius:3)
    canvas.text(v.aid,from:85,to:632,baseline:506,size:24,.demi,jade)
    canvas.box(666,490,16,16,rust,radius:3)
    canvas.text(v.label,from:694,to:1142,baseline:506,size:24,.demi,rust)
    canvas.box(58,545,1084,1,divider)
    canvas.text("CatCasa Rent Atlas   /   "+v.unit+"   /   "+v.n,from:57,to:799,baseline:591,size:24,.demi,pine)
    canvas.text("2026-12-26 UTC",from:805,to:1142,baseline:591,size:24,.demi,pine,rightAligned:true)
    try canvas.png().write(to:folder.appendingPathComponent("case-"+v.slug+".png"))
}
