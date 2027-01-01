// Run via cards.py using the CoreText canvas in term_budget.
let folder = URL(fileURLWithPath: CommandLine.arguments[1])
let records = try JSONDecoder().decode([[String]].self,from:Data(contentsOf:folder.appendingPathComponent("values.json")))
for entry in records {
    let t = Array(entry.dropFirst(2))
    precondition(t.count == 15)
    let c = Canvas(locale:Int(entry[1])!)
    let ink = color(0x142949)
    let lake = color(0x087062)
    let orange = color(0xb64016)
    c.box(0,0,1200,630,cream)
    c.box(0,0,1200,176,ink)
    c.text("CatCasa",from:53,to:208,baseline:58,size:35,.heavy,mint)
    c.text(t[0],from:243,to:750,baseline:57,size:29,.demi,cream)
    c.text("2027-01-01",from:881,to:1146,baseline:56,size:25,.demi,cream,rightAligned:true)
    c.text(t[1],from:48,to:1150,baseline:133,size:62,.bold,cream)
    c.text(t[2],from:52,to:785,baseline:234,size:30,.demi,ink)
    let limit = Int(t[4])!
    let start:CGFloat=393
    let scale:CGFloat=535/100000
    let mark=start+CGFloat(limit)*scale
    c.text(t[5],from:mark-45,to:1145,baseline:235,size:29,.bold,orange)
    for j in 0..<3 {
        let i = 6+j*3
        let y = CGFloat(300+85*j)
        let amount = Int(t[i+1])!
        precondition(amount<100000)
        let span = CGFloat(amount)*scale
        let shade = amount > limit ? orange : lake
        c.text(t[i],from:53,to:377,baseline:y+10,size:34,.bold,ink)
        c.box(start,y-11,535,22,color(0xe3e7ea),radius:6)
        c.box(start,y-11,span,22,shade,radius:6)
        c.text(t[i+2],from:946,to:1146,baseline:y+14,size:43,.bold,ink,rightAligned:true)
    }
    c.box(mark-3,250,7,258,cream)
    c.box(mark,250,2.5,258,orange)
    c.box(53,530,1094,2,color(0xb3c1c8))
    c.text(t[3],from:53,to:1147,baseline:590,size:30,.demi,ink)
    try c.png().write(to:folder.appendingPathComponent("waseda-"+entry[0]+".png"))
}
