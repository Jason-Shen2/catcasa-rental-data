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


// Build aggregate comparison charts for the default cases, never a visitor's own selections.
struct Entry: Decodable {
    let slug,nameA,nameB,unit,total,example,fx,snapshots,rates,diff,gap:String
    let localA,localB,priceA,priceB:String
    let widthA,widthB:Double
}
let folder = URL(fileURLWithPath: CommandLine.arguments[1])
let readings = try JSONDecoder().decode([Entry].self, from: FileHandle.standardInput.readDataToEndOfFile())
precondition(readings.count==12)
for (index,v) in readings.enumerated(){
    let canvas = Canvas(locale:index)
    canvas.box(0,0,1200,630,cream)
    canvas.box(0,0,1200,186,pine)
    canvas.text("CatCasa",from:58,to:217,baseline:66,size:34,.bold,mint)
    canvas.text(v.example+"   /   "+v.unit,from:249,to:997,baseline:65,size:26,.demi,muted)
    canvas.text(v.fx,from:1000,to:1142,baseline:66,size:29,.bold,yellow,rightAligned:true)
    canvas.text(v.nameA+"  ×  "+v.nameB,from:55,to:788,baseline:146,size:61,.bold,cream)
    canvas.text(v.total,from:825,to:1142,baseline:142,size:32,.demi,cream,rightAligned:true)
    for j in 0..<2 {
        let base = CGFloat(253+j*117)
        let tint = j==0 ? jade:rust
        let width = j==0 ? v.widthA:v.widthB
        precondition(width>0 && width<=1)
        canvas.text(j==0 ? v.nameA:v.nameB,from:58,to:330,baseline:base,size:33,.bold,tint)
        canvas.text(j==0 ? v.localA:v.localB,from:351,to:712,baseline:base,size:31,.demi,pine)
        canvas.text(j==0 ? v.priceA:v.priceB,from:735,to:1142,baseline:base,size:44,.bold,tint,rightAligned:true)
        canvas.box(58,base+23,1084,18,color(0xe2eae6),radius:7)
        canvas.box(58,base+23,1084*CGFloat(width),18,tint,radius:7)
    }
    canvas.box(58,453,1084,2,divider)
    canvas.text(v.diff,from:58,to:642,baseline:524,size:32,.demi,pine)
    canvas.text("≈ "+v.gap,from:680,to:1142,baseline:525,size:42,.bold,pine,rightAligned:true)
    canvas.text("CatCasa · "+v.snapshots+"  2026-12-26",from:58,to:640,baseline:592,size:23,.regular,pine)
    canvas.text("ECB · "+v.rates+"  2026-12-24",from:662,to:1142,baseline:592,size:23,.regular,pine,rightAligned:true)
    try canvas.png().write(to:folder.appendingPathComponent(v.slug).appendingPathComponent("comparison.png"))
}
