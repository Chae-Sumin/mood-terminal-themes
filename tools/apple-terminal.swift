import AppKit
// 인자로 파일 이름을 받는다 (기본 themes.json, 데일리는 daily.json)
let url = URL(fileURLWithPath: CommandLine.arguments.count > 1 ? CommandLine.arguments[1] : "themes.json")
var arr = try! JSONSerialization.jsonObject(with: Data(contentsOf: url)) as! [[String: Any]]
func col(_ h: String) -> Data {
  var v: UInt64 = 0; Scanner(string: String(h.dropFirst())).scanHexInt64(&v)
  let c = NSColor(srgbRed: CGFloat((v>>16)&255)/255, green: CGFloat((v>>8)&255)/255, blue: CGFloat(v&255)/255, alpha: 1)
  return try! NSKeyedArchiver.archivedData(withRootObject: c, requiringSecureCoding: false)
}
let names = ["black","red","green","yellow","blue","magenta","cyan","white"]
for i in arr.indices {
  let t = arr[i]; let n = t["normal"] as! [String:String]; let b = t["bright"] as! [String:String]
  var d: [String: Any] = ["name": t["name"]!, "type": "Window Settings", "ProfileCurrentVersion": 2.07,
    "BackgroundColor": col(t["bg"] as! String), "TextColor": col(t["fg"] as! String), "TextBoldColor": col(t["fg"] as! String),
    "CursorColor": col(t["cursor"] as! String), "SelectionColor": col(b["black"]!)]
  for k in names { let K = k.prefix(1).uppercased()+k.dropFirst(); d["ANSI\(K)Color"] = col(n[k]!); d["ANSIBright\(K)Color"] = col(b[k]!) }
  let x = try! PropertyListSerialization.data(fromPropertyList: d, format: .xml, options: 0)
  arr[i]["appleTerminal"] = String(data: x, encoding: .utf8)!
}
try! JSONSerialization.data(withJSONObject: arr).write(to: url)

print("ok", arr.count)
