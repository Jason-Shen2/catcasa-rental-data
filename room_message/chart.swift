
struct Panel: Decodable {
    let key: String
    let font: Int
    let labels: [String]
}
let destination = URL(fileURLWithPath:CommandLine.arguments[1])
let panels = try JSONDecoder().decode([Panel].self,from:FileHandle.standardInput.readDataToEndOfFile())
let ink = color(0x113b35)
let soft = color(0xdef1d9)
let grid = color(0xcbded4)
let accent = color(0xffbb72)
let page = color(0xfffcf3)
let thread = color(0x41685d)
for item in panels {
    let c = Canvas(locale:item.font)
    let w = item.labels
    c.box(0,0,1200,630,ink)
    c.text("CatCasa",from:59,to:242,baseline:81,size:36,.bold,page)
    c.text(w[1],from:256,to:600,baseline:81,size:27,.demi,soft)
    c.text(w[0],from:55,to:620,baseline:193,size:58,.bold,page)
    c.box(60,236,563,2,thread)
    for j in 0..<2 {
        let base = CGFloat(323 + 115*j)
        let tone = j==0 ? accent : soft
        c.box(61,base-26,21,21,tone,radius:2)
        c.text(w[3-j],from:102,to:409,baseline:base,size:34,.demi,page)
        c.text(j==0 ? "12 m²":"64 m²",from:423,to:625,baseline:base+2,size:52,.bold,tone,rightAligned:true)
        c.box(60,base+28,563,2,thread)
    }
    // One side is 8 m = 448 px. The top-left room covers 3 by 4 squares.
    let x:CGFloat = 689
    let y:CGFloat = 48
    let z:CGFloat = 56
    func box(_ a:CGFloat,_ b:CGFloat,_ len:CGFloat,_ ht:CGFloat,_ tone:CGColor,_ r:CGFloat=0) {
        c.box(x+a*z,y+b*z,len*z,ht*z,tone,radius:r)
    }
    func line(_ coords:[CGFloat],_ color:CGColor,_ width:CGFloat=2) {
        c.stroke(stride(from:0,to:coords.count,by:2).map{ i in
            CGPoint(x:x+coords[i]*z,y:y+coords[i+1]*z)
        },color,width:width)
    }
    box(0,0,8,8,soft)
    for i in 1..<8 {
        let a = CGFloat(i)
        line([a,0,a,8],grid,1.5)
        line([0,a,8,a],grid,1.5)
    }
    box(0,0,3,4,accent)
    for a in [1,2] {line([CGFloat(a),0,CGFloat(a),4],page,1.4)}
    for a in [1,2,3] {line([0,CGFloat(a),3,CGFloat(a)],page,1.4)}
    line([3,0,3,2.5],ink,6)
    line([0,4,3,4,3,3.5],ink,6)
    line([3,2,3.6,2],ink,6)
    line([4.6,2,6.5,2],ink,6)
    line([3.6,2,3.6,2.86,3.89,2.82,4.13,2.72,4.39,2.5,4.51,2.29,4.6,2],ink)
    line([7.5,2,8,2],ink,6)
    line([6,0,6,2],ink,6)
    line([0,5.8,2,5.8,2,6.23],ink,6)
    line([2,7.23,2,8],ink,6)
    line([2,7.23,3,7.23,2.92,6.85,2.7,6.52,2.38,6.31,2,6.23],ink)
    line([8,5,6,5,6,4],ink,6)
    line([3,2.5,2,2.5,2.03,2.75,2.13,3,2.3,3.21,2.5,3.38,2.75,3.47,3,3.5],ink)
    line([6.5,2,6.5,1,6.88,1.08,7.21,1.3,7.42,1.62,7.5,2],ink)
    box(3.5,7.88,1,0.13,ink)
    line([3.5,8,3.5,7,3.88,7.08,4.21,7.3,4.42,7.62,4.5,7.94],ink)
    box(0.33,0.3,1.42,2.12,ink,6)
    box(0.38,0.35,1.32,2.02,page,5)
    box(0.59,0.53,0.9,0.32,thread,6)
    line([0.39,1.06,1.66,1.06],ink)
    line([0.39,1.2,1.66,1.2],ink)
    box(0.33,2.89,1,0.8,ink,3)
    box(0.38,2.94,0.9,0.7,page,3)
    box(4.26,2.7,0.86,0.33,thread,9)
    box(4.26,4.17,0.86,0.33,thread,9)
    box(3.84,3.08,1.7,1.04,thread,15)
    box(3.91,3.15,1.56,0.9,page,13)
    box(6.23,5.42,1.38,2.19,thread,17)
    box(6.29,5.48,0.96,1,page,15)
    box(6.29,6.55,0.96,1,page,15)
    box(0.35,6.07,1.3,1.6,thread,33)
    box(0.43,6.15,1.14,1.44,page,31)
    box(3.58,0.4,1.82,0.94,thread,12)
    box(3.64,0.46,1.7,0.82,page,9)
    c.box(60,522,1076,2,thread)
    c.text(w[4],from:60,to:1138,baseline:586,size:33,.demi,page)
    try c.png().write(to:destination.appendingPathComponent(item.key+".png"))
}
