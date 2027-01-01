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
let rust = color(0x9e4016)
let jade = color(0x00675f)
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
let source = try String(contentsOf:folder.appendingPathComponent("semester-dates.csv"), encoding:.utf8)
let rows = source.split(separator:"\n").dropFirst().map { $0.split(separator:",",omittingEmptySubsequences:false).map(String.init) }
precondition(rows.count == 14 && Set(rows.map { $0[0] }).count == rows.count)
let row = rows[0]
precondition(row[0] == "brussels-june" && row[5]=="2027-06-25" && row[3]=="2027-06-26" && row[6]=="published")
precondition(row[7]=="153" && row[8]=="152" && row[10]=="1" && row[11]=="1")
let names = ["en","fr","de","zh","nl"]
let headings = ["Where will you sleep after check-out?", "Où dormir après la remise des clés ?", "Wo schläfst du nach der Rückgabe?", "退宿后还有考试，最后一晚住哪儿？", "Waar slaap je na de sleuteloverdracht?"]
let june = ["JUNE 2027", "JUIN 2027", "JUNI 2027", "2027 年 6 月", "JUNI 2027"]
let rooms = ["Room ends at 16:00", "Fin du logement à 16 h", "Auszug bis 16 Uhr", "16 点前退宿", "Sleutel in vóór 16 u"]
let title = ["Exchange housing", "Logement en échange", "Austauschsemester", "交换生住宿", "Kot op uitwisseling"]
let exams = ["Exam period ends", "Fin de la session", "Ende der Prüfungszeit", "考试期结束", "Einde examens"]
let gaps = ["1 night", "1 nuit", "1 Nacht", "1 晚", "1 nacht"]
let ifs = ["Example if you leave after an exam on 26 June.", "Exemple pour un départ après une épreuve le 26 juin.", "Beispiel bei Abreise nach einer Prüfung am 26. Juni.", "假设 6 月 26 日考完离开，需另找 6 月 25 日晚的住处。", "Als je na je examen op 26 juni vertrekt."]
for i in 0..<names.count {
    let c=Canvas(locale:i)
    c.box(0,0,1200,630,cream)
    c.box(0,0,1200,186,pine)
    c.text("CatCasa",from:60,to:225,baseline:68,size:33,.bold,mint)
    c.text(title[i],from:248,to:680,baseline:67,size:24,.demi,muted)
    c.text("Saint-Louis Bruxelles",from:695,to:1140,baseline:67,size:26,.demi,cream,rightAligned:true)
    c.text(headings[i],from:60,to:1140,baseline:144,size:i==3 ? 57 : 54,.bold,cream,tracking:-0.5)
    c.text(june[i],from:60,to:700,baseline:251,size:26,.bold,jade,tracking:i==3 ? 0 : 1.5)
    c.box(60,281,364,207,color(0xe5f2ee),radius:20)
    c.box(776,281,364,207,color(0xe5f2ee),radius:20)
    for (left,field) in [(CGFloat(60),5),(CGFloat(776),3)] {
        c.text(String(row[field].suffix(2)),from:left+28,to:left+335,baseline:400,size:111,.bold,pine)
        c.text(field==5 ? rooms[i] : exams[i],from:left+31,to:left+350,baseline:453,size:27,.demi,pine)
    }
    c.stroke([CGPoint(x:456,y:391),CGPoint(x:744,y:391)],rust,width:4)
    c.stroke([CGPoint(x:722,y:373),CGPoint(x:744,y:391),CGPoint(x:722,y:409)],rust,width:4)
    let lefts:[CGFloat]=[535,546,528,555,537]
    c.text(gaps[i],from:lefts[i],to:736,baseline:361,size:39,.bold,rust)
    c.box(60,527,1080,2,divider)
    c.text(ifs[i],from:60,to:1140,baseline:590,size:29,.demi,pine)
    try c.png().write(to:folder.appendingPathComponent("cover-\(names[i]).png"))
}
