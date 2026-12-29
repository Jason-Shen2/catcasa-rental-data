// macOS CoreText renderer. Compile with swiftc, pass an output directory,
// and pipe python3 -B -m campus_lines.charts to stdin.
import Foundation
import CoreText
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers

struct Chart: Decodable {
    var lang,school,city,kind,routes,captured,label,totalLabel,unionLabel:String
    var total,either,delta:Int
    var counts:[Int]
    var labels:[String]
}
func ink(_ rgb:Int) -> CGColor {
    return CGColor(red:CGFloat((rgb >> 16) & 255)/255,green:CGFloat((rgb >> 8) & 255)/255,blue:CGFloat(rgb & 255)/255,alpha:1)
}
let paper=ink(0xf8f7f1), text=ink(0x102f30), secondary=ink(0x405f5e)
let surface=ink(0x0e3e40), mint=ink(0xb9f2cd), light=ink(0xe8f5f0)
let palette=[ink(0x2665a4),ink(0xce651f),ink(0x08746a),ink(0xb6c3ba)]
let width=1200, height=630
let out=URL(fileURLWithPath:CommandLine.arguments[1],isDirectory:true)
let verify=CommandLine.arguments.contains("--check")
let rows = try JSONDecoder().decode([Chart].self,from:FileHandle.standardInput.readDataToEndOfFile())
guard rows.count==9 && Set(rows.map{$0.lang}).count==9 else {fatalError("Expected nine editions")}
for row in rows {
    let ctx=CGContext(data:nil,width:width,height:height,bitsPerComponent:8,bytesPerRow:width*4,space:CGColorSpace(name:CGColorSpace.sRGB)!,bitmapInfo:CGImageAlphaInfo.noneSkipLast.rawValue)!
    func rect(_ x:CGFloat,_ y:CGFloat,_ w:CGFloat,_ h:CGFloat,_ fill:CGColor) {
        ctx.setFillColor(fill)
        ctx.fill(CGRect(x:x,y:630-y-h,width:w,height:h))
    }
    @discardableResult
    func label(_ str:String,_ x:CGFloat,_ y:CGFloat,_ max:CGFloat,_ size:CGFloat,_ weight:String,_ fill:CGColor,_ right:Bool=false)->CGFloat{
        var fontSize=size
        while fontSize>=17{
            let family:String
            if row.lang=="zh" && str.unicodeScalars.contains(where:{$0.value>0x3400}) {
                family=weight=="Regular" ? "PingFangSC-Regular" : "PingFangSC-Semibold"
            }else if row.lang=="ja" && str.unicodeScalars.contains(where:{$0.value>0x3000}) {
                family=weight=="Regular" ? "HiraginoSans-W3" : "HiraginoSans-W6"
            }else{
                family="AvenirNext-"+weight
            }
            let font=CTFontCreateWithName(family as CFString,fontSize,nil)
            let attributes:[NSAttributedString.Key:Any] = [
                NSAttributedString.Key(kCTFontAttributeName as String):font,
                NSAttributedString.Key(kCTForegroundColorAttributeName as String):fill
            ]
            let line=CTLineCreateWithAttributedString(NSAttributedString(string:str,attributes:attributes))
            var asc:CGFloat=0, dsc:CGFloat=0
            let length=CGFloat(CTLineGetTypographicBounds(line,&asc,&dsc,nil))
            if length<=max{
                let start=right ? x+max-length : x
                precondition(start>=0 && start+length<=1200.01 && y-asc>=0 && y+dsc<=630)
                ctx.textPosition=CGPoint(x:start,y:630-y)
                CTLineDraw(line,ctx)
                return fontSize
            }
            fontSize-=0.5
        }
        fatalError("Text would overflow: "+str)
    }
    precondition(row.counts.count==4 && row.counts.reduce(0,+)==row.total)
    precondition(row.counts[2]==row.delta && row.total-row.counts[3]==row.either)
    rect(0,0,1200,630,paper)
    rect(0,0,1200,289,surface)
    rect(54,43,35,8,ink(0x91c6f3))
    rect(89,43,19,8,ink(0xffbb81))
    rect(108,43,33,8,mint)
    label("CatCasa",156,57,145,26,"Bold",light)
    label("Rental Data",276,57,180,25,"Regular",light)
    label(row.captured,761,57,385,23,"DemiBold",light,true)
    label(row.city+"    /    "+row.kind,54,116,712,26,"DemiBold",mint)
    let heading=label(row.school,54,187,707,54,"Bold",paper)
    label(row.routes,54,251,697,39,"DemiBold",light)
    label("+"+String(row.delta),800,182,346,104,"Bold",mint,true)
    let tag=label(row.label,753,247,393,26,"DemiBold",light,true)
    label(row.totalLabel,54,352,820,30,"DemiBold",text)
    label(String(row.total),923,352,223,36,"Bold",text,true)
    let base:CGFloat=54, span:CGFloat=1092
    var sum=0
    var sizes:[CGFloat]=[]
    for (i,n) in row.counts.enumerated(){
        let a=round(span*CGFloat(sum)/CGFloat(row.total))
        sum+=n
        let b=round(span*CGFloat(sum)/CGFloat(row.total))
        if b>a {rect(base+a,375,b-a,38,palette[i])}
        let left=base+CGFloat(i)*276
        rect(left,453,17,17,palette[i])
        sizes.append(label(row.labels[i],left+27,471,233,24,"DemiBold",secondary))
        label(String(n),left,520,250,39,"Bold",text)
    }
    rect(54,544,1092,1,ink(0xb0beb8))
    label(row.unionLabel,54,598,907,29,"DemiBold",text)
    label(String(row.either),974,598,172,40,"Bold",ink(0x00695d),true)
    let data=NSMutableData()
    let target=CGImageDestinationCreateWithData(data,UTType.png.identifier as CFString,1,nil)!
    CGImageDestinationAddImage(target,ctx.makeImage()!,nil)
    precondition(CGImageDestinationFinalize(target))
    let file=out.appendingPathComponent(row.lang+".png")
    if verify {
        let saved=try Data(contentsOf:file)
        precondition(saved==data as Data)
    }else{
        try (data as Data).write(to:file,options:.atomic)
    }
    print(row.lang,"heading",heading,"note",tag,"legend",sizes.min()!,"bytes",data.length)
}
