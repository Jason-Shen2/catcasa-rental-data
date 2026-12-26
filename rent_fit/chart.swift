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

let pine = color(0x123c35)
let lake = color(0x08755d)
let jade = color(0xcdebdc)
let yellow = color(0xf1bc50)
let paper = color(0xf6faf8)
let ink = color(0x172e34)
let muted = color(0x495e59)
let rule = color(0xd7e5df)
let softTrack = color(0xe3ece7)
let tintedPine = color(0x2b574b)
let linePine = color(0x548576)

enum Weight: String {
    case regular = "Regular"
    case demi = "DemiBold"
    case bold = "Bold"
    case heavy = "Heavy"
}

struct Canvas {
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

    func point(_ x: CGFloat, _ y: CGFloat, diameter: CGFloat) {
        let center = CGFloat(height) - y
        context.setFillColor(pine)
        context.fillEllipse(in: CGRect(x: x - diameter / 2, y: center - diameter / 2, width: diameter, height: diameter))
        let inset: CGFloat = 2
        let r = diameter / 2 - inset
        context.setFillColor(yellow)
        context.fillEllipse(in: CGRect(x: x - r, y: center - r, width: r * 2, height: r * 2))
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
        let han = value.unicodeScalars.contains { $0.value >= 0x3400 && $0.value < 0xa000 }
        let family = han ? (weight == .regular ? "PingFangSC-Regular" : "PingFangSC-Semibold") : "AvenirNext-\(weight.rawValue)"
        let font = CTFontCreateWithName(family as CFString, size, nil)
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


let folder = URL(fileURLWithPath: CommandLine.arguments[1])
let source = try String(contentsOf:folder.appendingPathComponent("budget-thresholds.csv"), encoding:.utf8)
let rows = source.split(separator:"\n").dropFirst().map { $0.split(separator:",").map(String.init) }.filter { $0[1] == "room" }
precondition(rows.count == 3 && rows.allSatisfy { $0[3] == "154" && $0[4] == "21239" && $0[0].hasPrefix("2026-12-26") })
let n = Int(rows[0][3])!
for zh in [false, true] {
    let c=Canvas()
    let tag=zh ? "zh" : "en"
    c.box(0,0,1200,630,color(0xfbfaf5))
    c.box(0,0,1200,9,pine)
    c.text("CatCasa",from:65,to:255,baseline:72,size:34,.bold,pine)
    c.text(zh ? "租金研究" : "RENTAL DATA",from:229,to:520,baseline:70,size:20,.demi,lake,tracking:1.2)
    c.text(zh ? "2026 年 12 月 26 日" : "26 DEC 2026",from:790,to:1135,baseline:70,size:22,.demi,muted,rightAligned:true)
    c.text(zh ? "月租 700 欧元，能覆盖多少地区？" : "How far does €700 go for a room?",from:64,to:1140,baseline:159,size:zh ? 54 : 61,.bold,pine,tracking:zh ? 0 : -1.4)
    c.text(zh ? "有多少个找房地区的单间月租中位数在预算内" : "Search areas with a median room rent at or below each monthly limit",from:66,to:1136,baseline:216,size:28,.regular,muted)
    for (i,row) in rows.enumerated() {
        let y=CGFloat(i)*84+252
        let cap=row[2], hits=Int(row[6])!
        if i == 1 { c.box(51,y-1,1098,80,pine,radius:12) }
        c.text("€"+cap,from:74,to:225,baseline:y+52,size:38,.demi,i == 1 ? paper : pine)
        c.box(241,y+25,652,26,i == 1 ? linePine : rule,radius:5)
        c.box(241,y+25,652*CGFloat(hits)/CGFloat(n),26,i == 1 ? yellow : lake,radius:5)
        c.text("\(hits) / \(n)",from:912,to:1117,baseline:y+52,size:36,.demi,i == 1 ? paper : pine,rightAligned:true)
    }
    c.box(66,531,1068,1.5,rule)
    c.text(zh ? "21,239 条独用卧室挂牌  ·  地区可能重叠  ·  请另查当前房源" : "21,239 private-room ads  ·  Areas may overlap  ·  Check current availability",from:66,to:1136,baseline:585,size:24,.regular,muted)
    try c.png().write(to:folder.appendingPathComponent("compare-"+tag+".png"))
}
