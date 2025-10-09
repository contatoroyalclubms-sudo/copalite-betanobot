"""
ROI Calibrator - Interactive tool to find correct screen coordinates
Helps you select the exact area where results appear
"""
import sys
from pathlib import Path
import json

sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    import pyautogui
    import cv2
    import numpy as np
    from PIL import ImageGrab
except ImportError:
    print("Missing dependencies. Install:")
    print("pip install pyautogui opencv-python pillow")
    sys.exit(1)


class ROICalibrator:
    """Interactive ROI calibration tool"""

    def __init__(self):
        self.roi = None
        self.screen_width, self.screen_height = pyautogui.size()

    def calibrate(self):
        """Run calibration"""
        print("=" * 60)
        print("📍 ROI CALIBRATOR - Find Result Area Coordinates")
        print("=" * 60)
        print()
        print(f"Screen Resolution: {self.screen_width}x{self.screen_height}")
        print()
        print("Instructions:")
        print("1. Open Betano Baccarat table in browser")
        print("2. Position browser so results are clearly visible")
        print("3. Come back here and press ENTER")
        print()

        input("Press ENTER when ready...")
        print()

        # Take screenshot
        print("📸 Taking screenshot...")
        screenshot = ImageGrab.grab()
        img = np.array(screenshot)
        img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)

        print("✅ Screenshot captured")
        print()
        print("🖱️  Now use your mouse to select the result area:")
        print("   1. Click and drag to select the rectangle")
        print("   2. Press ENTER when done")
        print("   3. Press 'c' to cancel and try again")
        print()

        # Let user select ROI
        clone = img.copy()
        cv2.namedWindow("Select ROI (press ENTER when done)")

        roi = cv2.selectROI("Select ROI (press ENTER when done)", clone, fromCenter=False)

        cv2.destroyAllWindows()

        if roi[2] == 0 or roi[3] == 0:
            print("❌ Invalid selection!")
            return None

        x, y, w, h = roi
        self.roi = (x, y, w, h)

        print()
        print("✅ ROI Selected:")
        print(f"   X: {x}")
        print(f"   Y: {y}")
        print(f"   Width: {w}")
        print(f"   Height: {h}")
        print()

        # Show preview
        print("📸 Showing preview of selected area...")
        roi_img = img[y:y+h, x:x+w]
        cv2.namedWindow("ROI Preview (press any key to continue)")
        cv2.imshow("ROI Preview (press any key to continue)", roi_img)
        cv2.waitKey(0)
        cv2.destroyAllWindows()

        # Confirm
        print()
        confirm = input("💾 Save this ROI? (Y/n): ").strip().lower()

        if confirm == 'n':
            print("❌ ROI not saved")
            return None

        # Save to config
        self.save_roi()

        return self.roi

    def save_roi(self):
        """Save ROI to config file"""
        config_path = Path(__file__).parent.parent / "config" / "roi_profiles.json"

        # Load existing
        if config_path.exists():
            with open(config_path, 'r') as f:
                profiles = json.load(f)
        else:
            profiles = {}

        # Add current resolution
        resolution_key = f"{self.screen_width}x{self.screen_height}"
        profiles[resolution_key] = {
            "x": self.roi[0],
            "y": self.roi[1],
            "width": self.roi[2],
            "height": self.roi[3]
        }

        # Save
        config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(config_path, 'w') as f:
            json.dump(profiles, f, indent=2)

        print()
        print(f"✅ ROI saved to {config_path}")
        print(f"   Resolution: {resolution_key}")
        print()

    def test_ocr(self):
        """Test OCR with selected ROI"""
        if not self.roi:
            print("❌ No ROI selected!")
            return

        print("🧪 Testing OCR with selected ROI...")
        print("   This will capture 10 frames and try to detect P/B/T")
        print()

        input("Press ENTER to start test...")

        from collector.ocr_stream import OCRStream
        import asyncio
        import time

        detected_results = []

        async def test_callback(symbol, timestamp):
            detected_results.append(symbol)
            print(f"   ✅ Detected: {symbol}")

        stream = OCRStream(
            roi=self.roi,
            fps=1.0,
            confidence_threshold=0.70
        )

        stream.on_result = test_callback

        async def run_test():
            task = asyncio.create_task(stream.start())

            # Run for 10 seconds
            await asyncio.sleep(10)

            stream.stop()
            await task

        asyncio.run(run_test())

        print()
        print("📊 Test Results:")
        print(f"   Detections: {len(detected_results)}")
        if detected_results:
            print(f"   Detected: {', '.join(detected_results)}")
            print("   ✅ OCR is working!")
        else:
            print("   ⚠️  No detections. Try:")
            print("      - Adjusting ROI")
            print("      - Checking if results are visible")
            print("      - Waiting for a new round")

        print()


def main():
    calibrator = ROICalibrator()

    while True:
        roi = calibrator.calibrate()

        if roi:
            # Test?
            test = input("🧪 Test OCR with this ROI? (Y/n): ").strip().lower()
            if test != 'n':
                calibrator.test_ocr()

            # Try again?
            again = input("🔄 Calibrate again? (y/N): ").strip().lower()
            if again != 'y':
                break
        else:
            break

    print()
    print("=" * 60)
    print("✅ Calibration complete!")
    print()
    print("Next steps:")
    print("1. Use the ROI values in main_auto.py")
    print("2. Or they're saved in config/roi_profiles.json")
    print("=" * 60)


if __name__ == '__main__':
    main()
