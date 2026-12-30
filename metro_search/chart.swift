
// Lines are ranked on the number of additional listings. The scale starts at zero.
struct Panel:Decodable {
    let tag: String
    let words: [String]
    let ids: [String]
    let values: [Int]
}
let out=URL(fileURLWithPath:CommandLine.arguments[1])
let panels=try JSONDecoder().decode([Panel].self,from:FileHandle.standardInput.readDataToEndOfFile())
let midnight=color(0x13283c), bluegrey=color(0x526679)
let rail=["M2":color(0x008764),"M3":color(0xf8b822),"M4":color(0x215db4),"M5":color(0x9a6bc5)]
for a in panels {
    let c=Canvas(locale:a.tag=="zh" ? 1 : 0)
    let w=a.words
    c.box(0,0,1200,630,cream)
    c.box(0,0,1200,219,midnight)
    c.box(60,38,24,24,color(0xf55d4e),radius:12)
    c.stroke([CGPoint(x:72,y:50),CGPoint(x:124,y:50)],color(0xf55d4e),width:7)
    c.box(117,41,18,18,midnight,radius:9)
    c.box(116,40,20,20,color(0xf55d4e),radius:10)
    c.box(121,45,10,10,midnight,radius:5)
    c.text(w[0],from:158,to:710,baseline:59,size:24,.bold,cream,tracking:1)
    c.text("CatCasa",from:856,to:1140,baseline:60,size:31,.bold,cream,rightAligned:true)
    c.text(w[1],from:56,to:1144,baseline:135,size:65,.bold,cream)
    c.text(w[2],from:61,to:1130,baseline:186,size:31,.demi,color(0xc4dfed))
    c.text(w[3],from:61,to:1130,baseline:262,size:24,.bold,bluegrey)
    let left:CGFloat=162, span:CGFloat=975
    let scale=span/160
    precondition(a.values.max()! <= 136)
    for i in 0..<4 {
        let y:CGFloat=287+CGFloat(i)*60
        let value=CGFloat(a.values[i])*scale
        c.text(a.ids[i],from:60,to:143,baseline:y+26,size:31,.bold,midnight)
        c.box(left,y+14,span,3,color(0xdfe4e1))
        c.box(left,y,value,30,rail[a.ids[i]]!,radius:3)
        c.box(left+value-24,y+7,16,16,cream,radius:8)
        c.box(left+value-19,y+12,6,6,rail[a.ids[i]]!,radius:3)
        c.box(left+value,y,116,30,cream)
        c.text("+\(a.values[i])",from:left+value+13,to:left+value+115,baseline:y+26,size:32,.bold,midnight)
    }
    c.box(61,532,1078,2,color(0xc6cfce))
    c.text(w[4],from:60,to:1138,baseline:570,size:22,.bold,midnight)
    c.text(w[5],from:60,to:1138,baseline:602,size:22,.regular,bluegrey)
    try c.png().write(to:out.appendingPathComponent(a.tag+".png"))
}
