import AppKit
// macOS 터미널(.terminal) 프로필을 테마마다 따로 만든다. 색을 sRGB NSColor로 저장해야 해서 macOS에서만 돈다.
// 사용 (site/ 안에서): swift ../tools/apple-terminal.swift themes.json apple        → site/apple/<slug>.terminal
//                      swift ../tools/apple-terminal.swift daily.json daily-apple   → site/daily-apple/<slug>.terminal
// 파일이 테마 하나에 약 110KB라 JSON에 넣지 않는다. 페이지는 받기를 누를 때만 이 파일을 가져온다.
let args = CommandLine.arguments
let url = URL(fileURLWithPath: args.count > 1 ? args[1] : "themes.json")
let outDir = URL(fileURLWithPath: args.count > 2 ? args[2] : "apple")
var arr = try! JSONSerialization.jsonObject(with: Data(contentsOf: url)) as! [[String: Any]]
try? FileManager.default.removeItem(at: outDir)
try! FileManager.default.createDirectory(at: outDir, withIntermediateDirectories: true)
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
  try! x.write(to: outDir.appendingPathComponent("\(t["slug"] as! String).terminal"))
  arr[i].removeValue(forKey: "appleTerminal")   // 예전 형식이 남아 있으면 지운다
}
try! JSONSerialization.data(withJSONObject: arr).write(to: url)
print("apple-terminal", arr.count, "→", outDir.lastPathComponent)
