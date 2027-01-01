// Table and magnitude strips. Both rows have the same denominator.
let folder = URL(fileURLWithPath: CommandLine.arguments[1])
let rows = try JSONDecoder().decode([[String]].self,from:Data(contentsOf:folder.appendingPathComponent("values.json")))
precondition(rows.count == 12)
for row in rows {
    let t=Array(row.dropFirst(2))
    precondition(t.count == 12)
    let c=Canvas(locale:Int(row[1])!)
    let paper=color(0xfcfbf6), dark=color(0x142e35), green=color(0x00665d), russet=color(0x9c3a14)
    let pale=color(0xace8d4)
    c.box(0,0,1200,630,paper)
    c.box(0,0,1200,183,dark)
    c.text("CatCasa",from:54,to:222,baseline:63,size:36,.heavy,pale)
    c.text(t[0],from:245,to:807,baseline:62,size:28,.demi,paper)
    c.text("2027-01-01",from:901,to:1142,baseline:62,size:27,.demi,paper,rightAligned:true)
    c.text(t[1],from:52,to:1140,baseline:147,size:75,.bold,paper)
    c.box(0,181,1200,6,pale)
    c.text(t[11],from:56,to:348,baseline:258,size:29,.demi,green)
    c.text(t[2],from:366,to:604,baseline:259,size:35,.bold,green,rightAligned:true)
    c.text(t[3],from:639,to:882,baseline:259,size:35,.bold,green,rightAligned:true)
    c.text(t[10],from:921,to:1143,baseline:258,size:28,.demi,russet,rightAligned:true)
    c.box(56,284,1088,2,color(0xb6cec6))
    c.box(56,432,1088,2,color(0xc9d4cb))
    let den=Int(t[7])!
    for j in 0..<2 {
        let y=CGFloat(368+149*j)
        let n=Int(t[6+2*j])!, b=Int(t[7+2*j])!
        precondition(0<n && n<=b && b<=den)
        c.text(t[4+j],from:56,to:392,baseline:y-5,size:36,.bold,dark)
        c.text(String(n),from:427,to:604,baseline:y,size:58,.demi,dark,rightAligned:true)
        c.text(String(b),from:683,to:882,baseline:y,size:58,.bold,dark,rightAligned:true)
        c.text("+"+String(b-n),from:918,to:1142,baseline:y,size:54,.bold,russet,rightAligned:true)
        let before=CGFloat(n)*1088/CGFloat(den)
        let extra=CGFloat(b-n)*1088/CGFloat(den)
        c.box(56,y+29,1088,15,color(0xe7e9e3))
        c.box(56,y+29,before,15,green)
        if extra>0 { c.box(56+before,y+29,extra,15,color(0xcc592b)) }
    }
    try c.png().write(to:folder.appendingPathComponent("example-"+row[0]+".png"))
}
