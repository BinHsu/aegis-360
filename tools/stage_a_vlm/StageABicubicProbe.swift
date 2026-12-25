// Weight-free isolation of bicubic coefficients; no production changes.
import Foundation
import CoreImage
import CoreImage.CIFilterBuiltins
import ImageIO

let arguments = CommandLine.arguments
guard arguments.count == 4 else { fatalError("expected frame, gray, output directory") }
let output = URL(fileURLWithPath: arguments[3], isDirectory: true)
let context = CIContext(options: [.cacheIntermediates: false])
var rows: [[String: Any]] = []
for (name, path) in zip(["frame", "gray"], arguments[1...2]) {
    guard let source = CGImageSourceCreateWithURL(URL(fileURLWithPath: path) as CFURL, nil),
          let image = CGImageSourceCreateImageAtIndex(source, 0, nil),
          image.width == 960, image.height == 540 else { fatalError("unexpected image") }
    for arm in ["default", "pillow"] {
        let tone = CIFilter.linearToSRGBToneCurve()
        tone.inputImage = CIImage(cgImage: image)
        let filter = CIFilter.bicubicScaleTransform()
        filter.inputImage = tone.outputImage!
        filter.scale = Float(544.0 / 540.0)
        filter.aspectRatio = Float(540.0 / 544.0)
        let defaultB = filter.parameterB
        let defaultC = filter.parameterC
        if arm == "pillow" { filter.parameterB = 0; filter.parameterC = 0.5 }
        let bounds = CGRect(x: 0, y: 0, width: 960, height: 544)
        let normalize = CIFilter.colorMatrix()
        normalize.inputImage = filter.outputImage!.cropped(to: bounds)
        normalize.rVector = CIVector(x: 2, y: 0, z: 0, w: 0)
        normalize.gVector = CIVector(x: 0, y: 2, z: 0, w: 0)
        normalize.bVector = CIVector(x: 0, y: 0, z: 2, w: 0)
        normalize.aVector = CIVector(x: 0, y: 0, z: 0, w: 1)
        normalize.biasVector = CIVector(x: -1, y: -1, z: -1, w: 0)
        var data = Data(count: 960 * 544 * 4 * 4)
        data.withUnsafeMutableBytes { pointer in
            context.render(normalize.outputImage!, toBitmap: pointer.baseAddress!,
                           rowBytes: 960 * 16, bounds: bounds, format: .RGBAf, colorSpace: nil)
        }
        let file = "\(name)-\(arm).rgba32f"
        try data.write(to: output.appendingPathComponent(file), options: .withoutOverwriting)
        rows.append(["file": file, "default_b": defaultB, "default_c": defaultC,
                     "b": filter.parameterB, "c": filter.parameterC])
        context.clearCaches()
    }
}
let result = try JSONSerialization.data(withJSONObject: rows, options: [.sortedKeys])
FileHandle.standardOutput.write(result)
