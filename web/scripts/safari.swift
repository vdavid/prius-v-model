// Opens a page in Safari's engine at iPhone size, without a window. Prints its errors, its memory, and its graphics memory, and saves a picture.
//   swiftc -O scripts/safari.swift -o .shots/safari && .shots/safari https://prius.veszelovszki.com/drive .shots/safari.png 27   # seconds to wait
import WebKit
import AppKit
let a = CommandLine.arguments, url = URL(string: a[1])!, out = a[2], wait = Double(a[3])!
class D: NSObject, WKNavigationDelegate, WKScriptMessageHandler {
  func userContentController(_ c: WKUserContentController, didReceive m: WKScriptMessage) { print("LOG", m.body) }
  func webViewWebContentProcessDidTerminate(_ w: WKWebView) { print("PAGE CRASHED") }
  func webView(_ w: WKWebView, didFail n: WKNavigation!, withError e: Error) { print("FAIL", e) }
}
let app = NSApplication.shared; app.setActivationPolicy(.prohibited)
let d = D(), c = WKWebViewConfiguration(); c.websiteDataStore = .nonPersistent()
c.userContentController.add(d, name: "log")
c.userContentController.addUserScript(WKUserScript(source: """
const s=(...x)=>webkit.messageHandlers.log.postMessage(x.map(String).join(' ').slice(0,900));
for(const k of ['error','warn']){const o=console[k];console[k]=(...x)=>{s(k,...x);o(...x)}}
addEventListener('error',e=>s('ERR',e.message||e.target?.src,e.filename,e.lineno),true);addEventListener('unhandledrejection',e=>s('REJ',e.reason?.stack||e.reason));

{const P=WebGL2RenderingContext.prototype,bufs=new Map(),texs=new Map();let peak=0;window.gpu=()=>{let b=0,t=0;bufs.forEach(v=>b+=v);texs.forEach(v=>t+=v);return {buffersMB:Math.round(b/1e6),texturesMB:Math.round(t/1e6),peakMB:Math.round(peak/1e6)}};
const note=()=>{let b=0;bufs.forEach(v=>b+=v);texs.forEach(v=>b+=v);peak=Math.max(peak,b)};
const cur={},ct={};const bb=P.bindBuffer;P.bindBuffer=function(t,b){cur[t]=b;return bb.call(this,t,b)};const bd=P.bufferData;P.bufferData=function(t,d,...r){bufs.set(cur[t],typeof d==='number'?d:(d?.byteLength||0));note();return bd.call(this,t,d,...r)};
const db=P.deleteBuffer;P.deleteBuffer=function(b){bufs.delete(b);return db.call(this,b)};
const bt=P.bindTexture;P.bindTexture=function(t,x){ct[t]=x;return bt.call(this,t,x)};const ts=P.texStorage2D;P.texStorage2D=function(t,l,f,w,h){const by={0x881A:8,0x8814:16,0x8058:4,0x8C43:4}[f]||4;texs.set(ct[t],w*h*by*(l>1?1.33:1)*(t===0x8513?6:1));note();return ts.call(this,t,l,f,w,h)};
const ti=P.texImage2D;P.texImage2D=function(t,l,f,...r){if(l===0){const [w,h]=r.length>4?r:[r[2]?.width||0,r[2]?.height||0];texs.set(ct[t],w*h*({0x881A:8,0x8814:16}[f]||4))}note();return ti.call(this,t,l,f,...r)};
const dt=P.deleteTexture;P.deleteTexture=function(b){texs.delete(b);return dt.call(this,b)};}
addEventListener('webglcontextlost',()=>s('CONTEXT LOST'),true);
""", injectionTime: .atDocumentStart, forMainFrameOnly: true))
let w = WKWebView(frame: NSRect(x: 0, y: 0, width: 393, height: 740), configuration: c)
w.customUserAgent = "Mozilla/5.0 (iPhone; CPU iPhone OS 26_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.1 Mobile/15E148 Safari/604.1"
w.navigationDelegate = d
w.setValue(false, forKey: "windowOcclusionDetectionEnabled")
let win = NSWindow(contentRect: w.frame, styleMask: .borderless, backing: .buffered, defer: false)
win.setFrameOrigin(NSPoint(x: -3000, y: -3000)); win.contentView = w; win.orderBack(nil)
w.load(URLRequest(url: url))
DispatchQueue.main.asyncAfter(deadline: .now() + wait) {
  w.evaluateJavaScript("JSON.stringify({gpu:gpu(),vis:document.visibilityState,w:innerWidth,sw:document.documentElement.scrollWidth,c:[...document.querySelectorAll('canvas')].map(c=>c.width+'x'+c.height),t:document.body.innerText.slice(0,300)})") { r, e in print(r ?? e ?? "")
    w.takeSnapshot(with: nil) { i, e in
      if let t = i?.tiffRepresentation { try? NSBitmapImageRep(data: t)!.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: out)) } else { print("no picture", e ?? "") }
      exit(0) } } }
func shell(_ c: String) -> String { let p = Process(), o = Pipe(); p.executableURL = URL(fileURLWithPath: "/bin/sh"); p.arguments = ["-c", c]; p.standardOutput = o; try? p.run(); let x = o.fileHandleForReading.readDataToEndOfFile(); return String(data: x, encoding: .utf8) ?? "" }
DispatchQueue.main.asyncAfter(deadline: .now() + wait - 3) {
  for k in ["_webProcessIdentifier", "_gpuProcessIdentifier"] { if let n = w.value(forKey: k) as? Int { print(k, shell("footprint \(n) 2>/dev/null | grep -iE 'phys_footprint'").split(separator: "\n").map { $0.trimmingCharacters(in: .whitespaces) }) } } }
app.run()
