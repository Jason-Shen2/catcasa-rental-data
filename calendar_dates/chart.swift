
// Use with the shared CoreText chart functions via cards.py.
let folder = URL(fileURLWithPath: CommandLine.arguments[1])
let records = try JSONDecoder().decode([[String]].self,from: Data(contentsOf:folder.appendingPathComponent("values.json")))
for entry in records {
    let t = Array(entry.dropFirst(2))
    precondition(t.count == 15)
    let c = Canvas(locale:Int(entry[1])!)
    let ink = color(0x173b35)
    c.box(0,0,1200,630,cream)
    c.box(0,0,1200,198,ink)
    c.text("CatCasa",from:54,to:214,baseline:59,size:33,.heavy,mint)
    c.text(t[1],from:235,to:521,baseline:58,size:26,.demi,cream)
    c.text(t[3],from:533,to:1148,baseline:58,size:29,.demi,cream,rightAligned:true)
    c.text(t[0],from:50,to:1150,baseline:148,size:66,.bold,cream)
    c.box(54,233,511,202,color(0xf7e9d2),radius:10)
    c.box(587,233,559,202,color(0xe4f0e7),radius:10)
    for (x,i,ref) in [(CGFloat(82),4,13),(CGFloat(615),6,14)] {
        let end:CGFloat = i == 4 ? 545 : 1127
        let accent = i == 4 ? rust : jade
        c.text(t[i],from:x,to:end,baseline:280,size:31,.bold,ink)
        c.text(t[i+1],from:x-3,to:end,baseline:375,size:100,.heavy,accent)
        c.text(t[ref],from:x,to:end,baseline:412,size:25,.demi,ink)
    }
    c.box(574,462,2,47,divider)
    c.text(t[8],from:55,to:357,baseline:497,size:26,.demi,ink)
    c.text(t[9],from:366,to:545,baseline:501,size:42,.bold,ink,rightAligned:true)
    c.text(t[10],from:603,to:931,baseline:497,size:26,.demi,ink)
    c.text(t[11],from:932,to:1147,baseline:501,size:42,.bold,ink,rightAligned:true)
    c.box(55,540,1090,2,divider)
    c.text("Spacest    /    "+t[2],from:55,to:689,baseline:595,size:26,.demi,jade)
    c.text(t[12],from:703,to:1148,baseline:595,size:25,.demi,ink,rightAligned:true)
    try c.png().write(to:folder.appendingPathComponent("spring-"+entry[0]+".png"))
}
