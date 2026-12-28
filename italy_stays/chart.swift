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

let cream = color(0xfbfaf5)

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
        else if locale==7 { family = weight == .regular ? "HiraginoSans-W3" : "HiraginoSans-W6" }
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



struct Measure:Decodable {
    let label,part,total,share:String
    let width:Double
}
struct Figure:Decodable {
    let folder,country,title:String
    let rows:[Measure]
}
let folder=URL(fileURLWithPath:CommandLine.arguments[1])
let source=FileHandle.standardInput.readDataToEndOfFile()
let pages=try JSONDecoder().decode([Figure].self,from:source)
precondition(pages.count==9)
let lagoon=color(0x103f4a)
let caption=color(0xc9f0de)
let sand=color(0xffbd84)
for (index,page) in pages.enumerated(){
    let c=Canvas(locale:index)
    c.box(0,0,1200,630,lagoon)
    c.stroke([CGPoint(x:58,y:52),CGPoint(x:81,y:33),CGPoint(x:104,y:52)],caption,width:4)
    c.stroke([CGPoint(x:66,y:49),CGPoint(x:66,y:73),CGPoint(x:96,y:73),CGPoint(x:96,y:49)],caption,width:4)
    c.text("CatCasa",from:122,to:335,baseline:65,size:35,.bold,caption)
    c.text(page.country+"  ·  2025",from:634,to:1144,baseline:65,size:35,.demi,sand,rightAligned:true)
    c.text(page.title,from:56,to:1144,baseline:161,size:68,.bold,cream)
    c.box(58,202,1086,1.5,color(0x68848b))
    for (j,row) in page.rows.enumerated(){
        let pos=CGFloat(284+155*j)
        let ink=j==0 ? caption:sand
        c.text(row.label,from:58,to:470,baseline:pos,size:35,.demi,cream)
        c.text(row.part+" / "+row.total,from:482,to:845,baseline:pos,size:32,.demi,cream,rightAligned:true)
        c.text(row.share,from:865,to:1143,baseline:pos,size:66,.heavy,ink,rightAligned:true)
        c.box(58,pos+28,1086,29,color(0x406b72),radius:5)
        c.box(58,pos+28,1086*CGFloat(row.width),29,ink,radius:5)
    }
    c.box(58,547,1086,1.5,color(0x68848b))
    c.text("Istat  ·  2025  /  DWELLINGS ÷ ALL",from:58,to:684,baseline:599,size:24,.demi,caption)
    c.text("CatCasa · 2026-12-28",from:692,to:1142,baseline:599,size:24,.demi,cream,rightAligned:true)
    try c.png().write(to:folder.appendingPathComponent(page.folder).appendingPathComponent("shares.png"))
}
