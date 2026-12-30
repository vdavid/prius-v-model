import Vision
import CoreImage
import Foundation
// cut-free <in> <out.png> [left,top,width,height]: cuts the foreground out of a photo, or a piece of one, with macOS's own model, offline
let a = CommandLine.arguments
var image = CIImage(contentsOf: URL(fileURLWithPath: a[1]))!
if a.count > 3 {
    let c = a[3].split(separator: ",").map { Double($0)! }
    image = image.cropped(to: CGRect(x: c[0], y: image.extent.height - c[1] - c[3], width: c[2], height: c[3]))
    image = image.transformed(by: CGAffineTransform(translationX: -image.extent.minX, y: -image.extent.minY))
}
let handler = VNImageRequestHandler(ciImage: image)
let request = VNGenerateForegroundInstanceMaskRequest()
try handler.perform([request])
guard let r = request.results?.first else { print("nothing found"); exit(1) }
print("\(a[1]): \(r.allInstances.count) things")
let buffer = try r.generateMaskedImage(ofInstances: r.allInstances, from: handler, croppedToInstancesExtent: false)
let out = CIImage(cvPixelBuffer: buffer)
try CIContext().writePNGRepresentation(of: out, to: URL(fileURLWithPath: a[2]), format: .RGBA8, colorSpace: CGColorSpace(name: CGColorSpace.sRGB)!)
