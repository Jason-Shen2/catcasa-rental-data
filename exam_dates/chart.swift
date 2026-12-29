// Two series of nights, from the first extended night through the final exam.
// Prefers native text shaping for localised labels. All dates are local, not UTC timestamps.
struct Window:Decodable {
    let tag:String, lang:Int, city:String, name:String, scope:String, label:String, number:String
    let left:String, right:String, first:String, last:String, before:String, during:String, caption:String
    let wait:Int, exam:Int
}
let target=URL(fileURLWithPath:CommandLine.arguments[1])
let rows=try JSONDecoder().decode([Window].self,from:FileHandle.standardInput.readDataToEndOfFile())
for row in rows {
    let c=Canvas(locale:row.lang)
    let plate=color(0x102e36), bright=color(0xb4f0d3), yellow=color(0xffc064)
    let text=color(0xfffcf4), secondary=color(0xc4dbdc)
    c.box(0,0,1200,630,plate)
    c.stroke([CGPoint(x:58,y:70),CGPoint(x:78,y:53),CGPoint(x:98,y:70)],bright,width:4)
    c.stroke([CGPoint(x:64,y:65),CGPoint(x:64,y:86),CGPoint(x:92,y:86),CGPoint(x:92,y:65)],bright,width:4)
    c.box(75,76,6,9,bright)
    c.text("CatCasa",from:116,to:290,baseline:82,size:38,.bold,text)
    c.text(row.label,from:372,to:1140,baseline:81,size:33,.demi,bright,rightAligned:true)
    c.box(58,115,1084,2,color(0x507277))
    c.text(row.city,from:57,to:536,baseline:198,size:62,.bold,text)
    c.text(row.number,from:567,to:1142,baseline:201,size:55,.bold,yellow,rightAligned:true)
    c.text(row.name+"   ·   "+row.scope,from:60,to:1140,baseline:254,size:33,.demi,secondary)
    c.text(row.left,from:60,to:551,baseline:328,size:30,.demi,secondary)
    c.text(row.right,from:590,to:1140,baseline:328,size:30,.demi,secondary,rightAligned:true)
    c.text(row.first,from:58,to:551,baseline:377,size:38,.bold,text)
    c.text(row.last,from:574,to:1142,baseline:377,size:37,.bold,text,rightAligned:true)
    let count=row.wait+row.exam
    precondition(count>0 && row.wait>=0 && row.exam>0)
    let gap:CGFloat=count>36 ? 2:4
    let unit=(1084+gap)/CGFloat(count)
    for i in 0..<count {
        c.box(58+CGFloat(i)*unit,412,unit-gap,37,i<row.wait ? bright:yellow,radius:3)
    }
    c.text(row.before+"    "+String(row.wait),from:60,to:577,baseline:507,size:29,.demi,bright)
    c.text(row.during+"    "+String(row.exam),from:600,to:1140,baseline:507,size:29,.demi,yellow,rightAligned:true)
    c.box(58,540,1084,2,color(0x507277))
    c.text(row.caption,from:60,to:1140,baseline:591,size:29,.demi,text)
    try c.png().write(to:target.appendingPathComponent(row.tag+".png"))
}
