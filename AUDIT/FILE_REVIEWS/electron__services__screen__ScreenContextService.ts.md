# AI semantic review: electron/services/screen/ScreenContextService.ts

- Status: COMPLETE
- Model: Gemini gemini-3.5-flash-lite (automated; not human sign-off)
- UTC: 2026-12-16T22:22:17.368143+00:00
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- SHA-256: 77294b87cd7d646136e92550f0c2ab1c4e89444c9dc4980cd450cd3be9523036
- Bytes: 6565
- Lines: 191

## Structured review

{
  "review_status": "COMPLETE",
  "summary": "Segment 1: Reviewed the ScreenContextService.ts file which provides legacy OCR-backed screen context extraction, caching, and screenshot helpers. The codebase notes that this pipeline is currently runtime-disabled in favor of a vision-provider fallback chain, but the service is retained for testing and potential future opt-in features.",
  "responsibilities": [
    "Manage screenshot captures and selective cropping via ScreenshotHelper",
    "Compute perceptual and quick image hashes for caching via ImageHashService",
    "Run OCR using OcrProviderManager with configured fallbacks and timeouts",
    "Cache and clean up OCR context results with a 5-minute TTL"
  ],
  "execution_flows": [
    {
      "flow_name": "captureScreen",
      "steps": [
        "Calls ScreenshotHelper.takeScreenshot() to get the path of a temporary screenshot file.",
        "Passes the path to captureScreenFromPath()."
      ]
    },
    {
      "flow_name": "captureCropper",
      "steps": [
        "Calls ScreenshotHelper.takeSelectiveScreenshot(captureArea) with optional bounds.",
        "Passes the resulting screenshot path to captureScreenFromPath()."
      ]
    },
    {
      "flow_name": "captureScreenFromPath",
      "steps": [
        "Computes perceptual hash via ImageHashService.computeHash(), falling back to quickHash() on failure.",
        "Checks ocrCache using the computed hash, returning cached context if within TTL.",
        "Invokes OcrProviderManager.recognize() with a timeout if cache misses.",
        "Stores the new ScreenContext in ocrCache, runs cache cleanup, and returns the context."
      ]
    }
  ],
  "dependencies_and_callers": [
    {
      "dependency_path": "electron/services/screen/ImageHashService.ts",
      "relationship": "Instantiates and uses ImageHashService to compute perceptual and quick hashes of screenshot paths."
    },
    {
      "dependency_path": "electron/ScreenshotHelper.ts",
      "relationship": "Instantiates and calls ScreenshotHelper to take full or selective screenshots."
    },
    {
      "dependency_path": "electron/services/screen/OcrProviderManager.ts",
      "relationship": "Uses getOcrProviderManager() to perform OCR text recognition."
    },
    {
      "dependency_path": "electron/services/__tests__/ScreenContextService.test.mjs",
      "relationship": "Test suite verifying service contract, cache behavior, and error handling."
    }
  ],
  "findings": [],
  "positive_controls": [
    "Graceful error handling when hashing or OCR recognition fails, preventing process crashes.",
    "Caching mechanism with time-to-live (TTL) and size tracking to optimize expensive OCR operations.",
    "Explicit runtime-disabled legacy flags informing developers not to add new runtime callers to this deprecated service."
  ],
  "unresolved_questions": [],
  "validation_not_run": [
    "Did not execute unit tests or runtime code since this is a static code review."
  ],
  "reviewed_line_ranges": [
    {
      "chunk": 1,
      "source_lines": "1-191",
      "model_ranges": [
        [
          1,
          191
        ]
      ]
    }
  ],
  "limitations": [
    "Static code review limited to the provided file and direct dependency context. Runtime behaviors of external modules (Sharp, Electron APIs) were not verified dynamically."
  ]
}
