
struct Chart: Decodable {
    let key: String
    let font: Int
    let series: [Int]
    let labels: [String]
}
let folder=URL(fileURLWithPath:CommandLine.arguments[1])
let rows=try JSONDecoder().decode([Chart].self,from:FileHandle.standardInput.readDataToEndOfFile())
let spruce=color(0x113f39)
let sea=color(0x136356)
let milk=color(0xf9f8ef)
let gray=color(0x46625a)
let mist=color(0xd8e2d9)
let copper=color(0xb54320)
let grain=color(0xffd895)
for row in rows {
    let c=Canvas(locale:row.font)
    let counts=row.series
    let w=row.labels
    precondition(counts.count==3 && counts[0] > counts[1] && counts[1]>0 && counts[2]>=counts[0])
    c.box(0,0,1200,630,milk)
    c.box(0,0,1200,182,spruce)
    c.text("CatCasa",from:57,to:237,baseline:60,size:35,.bold,milk)
    c.box(236,33,2,27,sea)
    c.text("JP",from:259,to:319,baseline:59,size:29,.bold,grain)
    c.text("XROSS HOUSE",from:720,to:952,baseline:57,size:26,.demi,milk,rightAligned:true)
    c.text("2026-12-31",from:971,to:1141,baseline:57,size:26,.regular,milk,rightAligned:true)
    c.text(w[0],from:55,to:1142,baseline:133,size:56,.bold,milk)
    c.text(w[1],from:58,to:1140,baseline:245,size:37,.demi,spruce)
    for j in 0..<2{
        let baseline=CGFloat(321+154*j)
        let tone=j==0 ? sea : copper
        c.text(w[2+j],from:59,to:724,baseline:baseline,size:34,.demi,gray)
        c.text(w[4+j],from:737,to:1142,baseline:baseline+1,size:41,.bold,spruce,rightAligned:true)
        let totalWidth:CGFloat=733
        let barWidth=totalWidth*CGFloat(counts[j])/CGFloat(counts[2])
        c.box(61,baseline+30,totalWidth,42,mist)
        c.box(61,baseline+30,barWidth,42,tone)
        c.text(String(counts[j]),from:822,to:990,baseline:baseline+81,size:74,.bold,tone,rightAligned:true)
        c.text("/ "+String(counts[2]),from:1009,to:1143,baseline:baseline+79,size:38,.demi,gray)
    }
    try c.png().write(to:folder.appendingPathComponent(row.key+".png"))
}
