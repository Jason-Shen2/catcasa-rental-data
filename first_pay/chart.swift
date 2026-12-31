
struct Panel: Decodable {
    let key: String
    let font: Int
    let rtl: Bool
    let stamp: String
    let labels: [String]
    let ratio: CGFloat
}
let destination = URL(fileURLWithPath:CommandLine.arguments[1])
let source = FileHandle.standardInput.readDataToEndOfFile()
let panels = try JSONDecoder().decode([Panel].self, from:source)
let ink = color(0x143a36)
let soft = color(0xbdead4)
let orange = color(0xffc17c)
let mid = color(0x32564e)
for item in panels {
    let c = Canvas(locale:item.font)
    let w = item.labels
    c.box(0,0,1200,630,ink)
    c.box(60,38,45,38,soft,radius:6)
    c.box(60,47,45,4,ink)
    c.box(69,31,4,13,orange)
    c.box(92,31,4,13,orange)
    c.box(83,57,12,12,ink,radius:6)
    c.text(w[0],from:126,to:838,baseline:68,size:29,.demi,soft,rightAligned:item.rtl)
    c.text("CatCasa",from:905,to:1138,baseline:69,size:36,.bold,cream,rightAligned:true)
    c.text(w[1],from:58,to:1142,baseline:163,size:61,.bold,cream,rightAligned:item.rtl)
    c.box(60,214,1080,2,mid)
    for j in 0..<2 {
        let y = 300 + CGFloat(j)*134
        let ratio:CGFloat = j==0 ? item.ratio : 1
        let tint = j==0 ? soft : orange
        if item.rtl {
            c.text(w[2+2*j],from:468,to:1140,baseline:y,size:32,.demi,cream,rightAligned:true)
            c.text(w[3+2*j],from:60,to:447,baseline:y,size:48,.bold,tint)
        } else {
            c.text(w[2+2*j],from:60,to:732,baseline:y,size:32,.demi,cream)
            c.text(w[3+2*j],from:753,to:1140,baseline:y,size:48,.bold,tint,rightAligned:true)
        }
        c.box(60,y+23,1080,24,mid,radius:9)
        c.box(item.rtl ? 1140 - 1080*ratio : 60,y+23,1080*ratio,24,tint,radius:9)
    }
    c.box(60,539,1080,2,mid)
    c.text(w[6],from:60,to:653,baseline:593,size:25,.bold,soft)
    c.text(item.stamp,from:714,to:1140,baseline:593,size:23,.demi,cream,rightAligned:true)
    try c.png().write(to:destination.appendingPathComponent(item.key+".png"))
}
