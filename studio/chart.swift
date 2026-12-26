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
        let font = CTFontCreateWithName("AvenirNext-\(weight.rawValue)" as CFString, size, nil)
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

struct Prices: Decodable {
    var n: Int
    var median: Double
}
struct Area: Decodable {
    var id: String
    var room, studio: Prices
}
struct Snapshot: Decodable {
    var observed_utc: String
    var areas: [Area]
}

let source = URL(fileURLWithPath: CommandLine.arguments[1])
let target = URL(fileURLWithPath: CommandLine.arguments[2])
let snapshot = try JSONDecoder().decode(Snapshot.self, from: Data(contentsOf: source))
precondition(snapshot.observed_utc.starts(with: "2026-12-26T"))
let porta = snapshot.areas.first{$0.id == "porto"}!
let lis = snapshot.areas.first{$0.id == "lisbon"}!
let pt = CommandLine.arguments.contains("--pt")
let canvas = Canvas()
canvas.box(0,0,1200,630,paper)
canvas.box(0,0,1200,182,pine)
canvas.text("CatCasa",from:56,to:300,baseline:57,size:31,.bold,jade)
canvas.text(pt ? "26 DEZ 2026" : "26 DEC 2026",from:810,to:1144,baseline:55,size:22,.demi,jade,rightAligned:true,tracking:1.7)
canvas.text(pt ? "Quarto ou estúdio no Porto e em Lisboa?" : "Room or studio in Porto and Lisbon?",from:54,to:1158,baseline:138,size:52,.bold,paper)
canvas.text(pt ? "Renda mensal anunciada · mediana" : "Median monthly asking rent",from:56,to:788,baseline:239,size:29,.demi,ink)
for (index, city) in ["Porto",pt ? "Lisboa" : "Lisbon"].enumerated(){
    let x = CGFloat(813+index*160)
    canvas.box(x,215,24,24,index==0 ? lake: yellow,radius:4)
    canvas.text(city,from:x+34,to:x+157,baseline:237,size:25,.demi,ink)
}
func label(_ n: Double) -> String {
    let formatter = NumberFormatter()
    formatter.locale = Locale(identifier:"en_US_POSIX")
    formatter.numberStyle = .decimal
    formatter.usesGroupingSeparator = true
    formatter.groupingSize = 3
    formatter.groupingSeparator = pt ? " " : ","
    formatter.decimalSeparator = pt ? "," : "."
    formatter.minimumFractionDigits = n == n.rounded() ? 0 : 2
    let number = formatter.string(from: NSNumber(value:n))!
    return pt ? number + " €" : "€" + number
}
for (i,kind) in (pt ? ["Quarto","Estúdio"] : ["Room","Studio"]).enumerated(){
    let y = CGFloat(285+138*i)
    canvas.text(kind,from:55,to:199,baseline:y+56,size:34,.bold,pine)
    for (j,city) in [porta,lis].enumerated(){
        let group = i==0 ? city.room : city.studio
        let dy = y + CGFloat(j*51)
        let w = CGFloat(group.median) * 0.475
        canvas.box(218,dy,665,36,softTrack,radius:3)
        canvas.box(218,dy,w,36,j==0 ? lake:yellow,radius:3)
        canvas.text(label(group.median),from:902,to:1145,baseline:dy+30,size:32,.bold,ink)
        canvas.text("n=\(group.n)",from:228,to:218+w,baseline:dy+26,size:20,.demi,j==0 ? paper:ink)
    }
}
canvas.box(0,560,1200,70,jade)
canvas.text(pt ? "Anúncios de longa duração da CatCasa. As despesas podem acrescer." : "Long-term ads in the CatCasa catalogue. Bills may be extra.",from:56,to:1144,baseline:603,size:23,.demi,pine)
try canvas.png().write(to:target)
