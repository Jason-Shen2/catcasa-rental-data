
struct RentChart: Decodable {
    let key:String
    let font:Int
    let series:[Int]
    let labels:[String]
}
let folder=URL(fileURLWithPath:CommandLine.arguments[1])
let groups=try JSONDecoder().decode([RentChart].self,from:FileHandle.standardInput.readDataToEndOfFile())
let sky=color(0xf8f8f1)
let lake=color(0x006b56)
let ember=color(0xa44422)
let dark=color(0x16362e)
let dim=color(0x456158)
let grey=color(0xdfe6dd)
for g in groups{
    let c=Canvas(locale:g.font)
    let t=g.labels
    precondition(g.series.count==4 && t.count==12)
    c.box(0,0,1200,630,sky)
    c.box(0,0,1200,89,dark)
    c.stroke([CGPoint(x:49,y:49),CGPoint(x:67,y:31),CGPoint(x:85,y:49)],mint,width:4)
    c.stroke([CGPoint(x:55,y:45),CGPoint(x:55,y:61),CGPoint(x:79,y:61),CGPoint(x:79,y:45)],mint,width:4)
    c.text("CatCasa",from:99,to:272,baseline:58,size:35,.bold,cream)
    c.text(t[1],from:302,to:1150,baseline:56,size:29,.demi,mint,rightAligned:true)
    c.text(t[0],from:48,to:1150,baseline:167,size:61,.bold,dark)
    let names=["Lyon 2  ·  Berges du Rhône","Bologna  ·  Palazzo Poggi"]
    for i in 0..<2{
        let y:CGFloat=233+CGFloat(i)*184
        c.text(names[i],from:50,to:685,baseline:y,size:32,.bold,dark)
        c.text(t[5],from:692,to:1020,baseline:y,size:22,.regular,dim,rightAligned:true)
        c.text(t[10+i],from:1032,to:1151,baseline:y,size:34,.bold,dark,rightAligned:true)
        for j in 0..<2{
            let h=y+CGFloat(j)*49+43
            let v=g.series[i*2+j]
            precondition(v>0 && v<=800)
            let tone=j==0 ? lake : ember
            c.text(t[3+j],from:51,to:283,baseline:h+4,size:25,.demi,dim)
            c.box(290,h-17,686,23,grey)
            c.box(290,h-17,686*CGFloat(v)/800,23,tone)
            c.text(t[6+i*2+j],from:986,to:1151,baseline:h+7,size:36,.bold,tone,rightAligned:true)
        }
    }
    c.box(49,357,1101,1,divider)
    c.box(49,547,1101,1,divider)
    c.text("CatCasa  /  Spacest.com",from:49,to:722,baseline:597,size:24,.demi,dim)
    c.text(t[2],from:767,to:1150,baseline:597,size:24,.demi,dim,rightAligned:true)
    try c.png().write(to:folder.appendingPathComponent(g.key+".png"))
}
