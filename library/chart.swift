// Invoked via python3 -m library.cards using the drawing primitives in term_budget/chart.swift.
struct Chart: Decodable {
    let tag,stat,city,unit,country,count,median,lower,upper,label: String
    let lang: Int
    let mark: Double
    let prices: [String]
}

let target=URL(fileURLWithPath:CommandLine.arguments[1])
let charts=try JSONDecoder().decode([Chart].self,from:FileHandle.standardInput.readDataToEndOfFile())
for item in charts {
    let c = Canvas(locale:item.lang)
    let plate=color(0x093f3e)
    let bright=color(0xa5ecce)
    let honey=color(0xffc56d)
    c.box(0,0,1200,630,plate)
    c.stroke([CGPoint(x:58,y:70),CGPoint(x:78,y:53),CGPoint(x:98,y:70)],bright,width:4)
    c.stroke([CGPoint(x:64,y:65),CGPoint(x:64,y:86),CGPoint(x:92,y:86),CGPoint(x:92,y:65)],bright,width:4)
    c.box(72,70,4,5,bright)
    c.box(80,70,4,5,bright)
    c.text("CatCasa",from:116,to:290,baseline:82,size:38,.bold,cream)
    c.text(item.label,from:306,to:769,baseline:80,size:29,.demi,bright)
    c.text("2026-12-26   UTC",from:800,to:1142,baseline:80,size:28,.demi,cream,rightAligned:true)
    c.box(58,113,1084,2,color(0x517874))
    c.text(item.city+"  ·  "+item.country,from:58,to:680,baseline:195,size:57,.bold,cream)
    c.text(item.unit,from:705,to:1142,baseline:193,size:35,.demi,bright,rightAligned:true)
    c.text(item.stat+"  ·  "+item.median,from:60,to:849,baseline:257,size:34,.demi,cream)
    c.text(item.count,from:850,to:1142,baseline:256,size:29,.demi,muted,rightAligned:true)
    c.text(item.prices[1],from:54,to:1142,baseline:383,size:118,.bold,honey)
    let marker=60+CGFloat(item.mark)*10.80
    c.box(60,445,1080,17,bright)
    c.box(59,434,5,39,bright)
    c.box(1136,434,5,39,bright)
    c.box(marker-10,417,20,73,plate)
    c.box(marker-5,422,10,63,honey,radius:3)
    c.text(item.prices[0],from:58,to:573,baseline:530,size:43,.bold,cream)
    c.text(item.prices[2],from:627,to:1142,baseline:530,size:43,.bold,cream,rightAligned:true)
    c.text(item.lower,from:58,to:573,baseline:578,size:29,.demi,muted)
    c.text(item.upper,from:627,to:1142,baseline:578,size:29,.demi,muted,rightAligned:true)
    try c.png().write(to:target.appendingPathComponent(item.tag+".png"))
}
