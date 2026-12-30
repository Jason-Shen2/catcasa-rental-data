// Default comparison, cumulative count by stay length. No estimates of availability.
struct Stay: Decodable {
    let tag,city,unit,title,cap,months,label,qualify,note,base,subset:String
    let lang,period,within:Int
    let counts:[Int]
}
let target=URL(fileURLWithPath:CommandLine.arguments[1])
let cases=try JSONDecoder().decode([Stay].self,from:FileHandle.standardInput.readDataToEndOfFile())
precondition(cases.count==12)
for v in cases {
    precondition(v.within>0 && v.counts.count==12 && v.counts.sorted()==v.counts && v.counts.last!<=v.within)
    let c=Canvas(locale:v.lang)
    let ink=color(0x092f2a), leaf=color(0xd8f2dc), sand=color(0xf8f7f1), amber=color(0xffc17e)
    let dim=color(0xbad8cf), sea=color(0x397868)
    c.box(0,0,1200,630,sand)
    c.box(0,0,1200,472,ink)
    c.stroke([CGPoint(x:58,y:64),CGPoint(x:78,y:47),CGPoint(x:98,y:64)],leaf,width:4)
    c.stroke([CGPoint(x:64,y:59),CGPoint(x:64,y:80),CGPoint(x:92,y:80),CGPoint(x:92,y:59)],leaf,width:4)
    c.box(75,70,6,9,leaf)
    c.text("CatCasa",from:114,to:287,baseline:76,size:38,.bold,sand)
    c.text(v.title,from:335,to:1142,baseline:75,size:33,.demi,leaf,rightAligned:true)
    c.box(58,105,1084,1,sea)
    c.text(v.city,from:55,to:535,baseline:185,size:60,.bold,sand)
    c.text(v.unit,from:59,to:529,baseline:230,size:32,.demi,dim)
    c.text(v.cap,from:59,to:530,baseline:282,size:32,.demi,sand)
    c.text(v.months+"   "+String(v.period),from:596,to:1142,baseline:170,size:33,.bold,amber,rightAligned:true)
    c.text(v.subset,from:51,to:251,baseline:391,size:95,.bold,amber)
    c.text(v.qualify,from:59,to:549,baseline:439,size:29,.demi,amber)
    c.text("/  "+v.base,from:251,to:544,baseline:389,size:63,.demi,dim)
    c.text(v.label,from:252,to:533,baseline:331,size:24,.demi,dim)
    for i in 0...2 { c.box(599,206+CGFloat(i)*90,543,1,sea) }
    for i in 0..<12{
        let x:CGFloat=601+CGFloat(i)*46
        let h:CGFloat=180*CGFloat(v.counts[i])/CGFloat(v.within)
        let chosen=(i+1==v.period)
        if h>0 {c.box(x,386-h,34,h,chosen ? amber:leaf,radius:min(h/2,4))}
        if chosen {c.box(x,391,34,4,amber)}
        let inset:CGFloat=i<9 ? 9:2
        c.text(String(i+1),from:x+inset,to:x+38,baseline:431,size:25,chosen ? .bold:.demi,chosen ? amber:dim)
    }
    c.text("CATCASA.IO    /    SPACEST    ·    2026-12-30",from:60,to:1140,baseline:536,size:24,.bold,jade,tracking:1.4)
    c.text(v.note,from:60,to:1140,baseline:586,size:29,.demi,ink)
    try c.png().write(to:target.appendingPathComponent(v.tag+".png"))
}
