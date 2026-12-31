
struct Entry: Decodable {
    let key: String
    let font: Int
    let words: [String]
    let values: [[Int]]
}
let folder=URL(fileURLWithPath:CommandLine.arguments[1])
let rows=try JSONDecoder().decode([Entry].self,from:FileHandle.standardInput.readDataToEndOfFile())
let dark=color(0x162e3b), blue=color(0x195671), fire=color(0xaf381a)
let paper=color(0xfaf7ee), rule=color(0xc6cabf), wheat=color(0xf6d076)
for r in rows {
    let c=Canvas(locale:r.font)
    let w=r.words
    c.box(0,0,1200,630,paper)
    c.box(0,0,17,630,fire)
    c.text("CatCasa",from:60,to:295,baseline:62,size:38,.bold,dark)
    c.text(w[0],from:298,to:1145,baseline:59,size:30,.demi,fire,rightAligned:true)
    c.text(w[1],from:58,to:1148,baseline:142,size:61,.bold,dark)
    c.box(62,178,1078,2,dark)
    c.text(w[2]+"   ·   JPY",from:62,to:611,baseline:228,size:29,.demi,dark)
    c.text("A   305",from:655,to:831,baseline:230,size:34,.bold,blue,rightAligned:true)
    c.text("B   203",from:900,to:1106,baseline:230,size:34,.bold,fire,rightAligned:true)
    func x(_ v:Int)->CGFloat{205+CGFloat(v)*842/12000}
    func y(_ v:Int)->CGFloat{506-CGFloat(v-65000)*232/12000}
    func money(_ v:Int)->String{
        if v==0{return "0"}
        let sep = r.key=="id" ? "." : ","
        return String(v/1000)+sep+"000"
    }
    for v in [65000,71000,77000]{
        let here=y(v)
        c.box(204,here,864,2,rule)
        c.text(money(v),from:42,to:177,baseline:here+10,size:29,.demi,dark,rightAligned:true)
    }
    for v in [0,6000,8000,12000]{
        c.box(x(v)-1,267,2,247,rule)
        c.text(money(v),from:x(v)-94,to:x(v)+(v==0 ? 9 : v==12000 ? 44 : 36),baseline:554,size:28,.demi,dark,rightAligned:true)
    }
    let vv=r.values
    precondition(vv.count==13 && vv[6][0]==vv[6][1] && vv[8][1]==71000 && vv[12][0]==77000)
    for j in 0...1 {
        let ink = j==0 ? blue : fire
        let path = vv.enumerated().map{CGPoint(x:x($0.offset*1000),y:y($0.element[j]))}
        c.stroke(path,ink,width:9)
        for i in [0,12] {
            let v=path[i]
            c.box(v.x-9,v.y-9,18,18,ink,radius:j==0 ? 9:0)
        }
        c.text(j==0 ? "A":"B",from:1075,to:1143,baseline:y(vv.last![j])+11,size:32,.heavy,ink)
    }
    c.box(x(6000)-15,y(71000)-15,30,30,dark,radius:15)
    c.box(x(6000)-9,y(71000)-9,18,18,wheat,radius:9)
    c.text(w[3]+"   ·   JPY",from:59,to:1143,baseline:606,size:30,.demi,dark,rightAligned:true)
    try c.png().write(to:folder.appendingPathComponent(r.key+".png"))
}
