// Read the text in pictures with the macOS Vision library.
// Usage: ocr picture1.png picture2.png ...
// Prints one line per piece of text: file, x, y (centre, 0 to 1 from the top left), text.
import AppKit
import Foundation
import Vision

for path in CommandLine.arguments.dropFirst() {
    guard let image = NSImage(contentsOfFile: path),
          let cg = image.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
        print("\(path)\t-1\t-1\tCANNOT READ")
        continue
    }
    let request = VNRecognizeTextRequest()
    request.recognitionLevel = .accurate
    request.usesLanguageCorrection = false
    request.recognitionLanguages = ["it-IT"]
    try? VNImageRequestHandler(cgImage: cg, options: [:]).perform([request])
    for result in request.results ?? [] {
        guard let best = result.topCandidates(1).first else { continue }
        let box = result.boundingBox
        let text = best.string.replacingOccurrences(of: "\n", with: " ")
        print("\(path)\t\(box.midX)\t\(1 - box.midY)\t\(text)")
    }
}
