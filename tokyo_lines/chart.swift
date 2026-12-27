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

let pine = color(0x142b41)
let mint = color(0x85e2c9)
let cream = color(0xfbfaf5)
let muted = color(0xc6daeb)
let yellow = color(0xffbf75)
let lavender = color(0xcdbdff)
let jade = color(0x00675f)
let divider = color(0x506984)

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
        let family = locale == 1 && (han || value.unicodeScalars.contains { (0x3000...0x30ff).contains($0.value) }) ? (weight == .regular ? "HiraginoSans-W3" : "HiraginoSans-W6") : han ? (weight == .regular ? "PingFangSC-Regular" : "PingFangSC-Semibold") : "AvenirNext-\(weight.rawValue)"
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
let source = try String(contentsOf:folder.appendingPathComponent("tokyo-line-pairs.csv"), encoding:.utf8)
let rows = source.split(separator:"\n").dropFirst().map { $0.split(separator:",",omittingEmptySubsequences:false).map(String.init) }
precondition(rows.count==7590)
let match = rows.filter { $0[1]=="80000" && $0[2]=="10" && $0[6]=="Y" && $0[8]=="F" }
precondition(match.count==1 && match[0][0].hasPrefix("2026-12-27"))
let values = match[0].dropFirst(10).map { Int($0)! }
precondition(values == [15,14,2,13,1,16])
let bins = [values[2],values[3],values[4]]
let total = values[5]
for i in 0...2 {
    let pick = { (en:String,ja:String,zh:String) -> String in [en,ja,zh][i] }
    let c = Canvas(locale:i)
    c.box(0,0,1200,630,pine)
    c.box(0,0,1200,10,mint)
    c.text("CatCasa",from:60,to:258,baseline:76,size:36,.bold,cream,tracking:-1.6)
    c.text(pick("TOKYO   /   FURNISHED APARTMENTS","東京    /    家具家電付きアパート","东京    /    带家具公寓"),from:264,to:1140,baseline:73,size:23,.demi,mint,rightAligned:true,tracking:0.5)
    c.box(60,101,1080,1,divider)
    c.text(pick("Two lines, how many different ads?","2路線を検索すると、何件見つかる？","东京租房，多查一条线能多找到多少？"),from:60,to:1140,baseline:186,size:55,.bold,cream,tracking:-1.2)
    c.text(pick("Starting rent up to ¥80,000 a month   ·   10 min walk to a station","募集賃料の下限は月8万円以下   ·   駅まで徒歩10分以内","月租起价不超过 8 万日元   ·   步行到站不超过 10 分钟"),from:60,to:1140,baseline:237,size:28,.regular,muted)
    c.text(pick("Yurakucho","有楽町線","有乐町线")+"   \(values[0])",from:60,to:465,baseline:310,size:30,.demi,mint)
    c.text(pick("Fukutoshin","副都心線","副都心线")+"   \(values[1])",from:520,to:1140,baseline:310,size:30,.demi,yellow,rightAligned:true)
    var px: CGFloat = 60
    for j in 0...2 {
        let tint = [mint, lavender, yellow][j]
        let wide = 1080 * CGFloat(bins[j]) / CGFloat(total)
        c.box(px+1,332,wide-2,72,tint,radius:4)
        let label = j==1 ? pick("\(bins[j]) shared ads","重複 \(bins[j]) 件","重复 \(bins[j]) 条") : String(bins[j])
        let half:CGFloat = j==1 ? [83,72,60][i] : 10
        c.text(label,from:px+wide/2-half,to:px+wide-5,baseline:380,size:30,.bold,pine)
        px += wide
    }
    c.text("\(values[0]) + \(values[1]) − \(values[3]) = \(total)",from:60,to:603,baseline:505,size:63,.bold,cream,tracking:-1)
    c.text(pick("Only 1 extra ad","新たに見つかるのは1件","多搜一条线，只多 1 条"),from:610,to:1140,baseline:500,size:39,.demi,yellow,rightAligned:true,tracking:-0.75)
    c.box(60,551,1080,1,divider)
    c.text(pick("CatCasa   ·   XROSS HOUSE ads   ·   27 Dec 2026 UTC","CatCasa   ·   XROSS HOUSEの掲載   ·   2026年12月28日（日本時間）","CatCasa   ·   XROSS HOUSE 挂牌   ·   2026 年 12 月 27 日 UTC"),from:60,to:1140,baseline:598,size:23,.regular,muted)
    try c.png().write(to:folder.appendingPathComponent("lines-"+pick("en","ja","zh")+".png"))
}
