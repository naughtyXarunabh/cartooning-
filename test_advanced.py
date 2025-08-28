import cv2
import numpy as np
from pathlib import Path

class AdvancedCartoonizer:
    def __init__(self):
        self.output_dir = "output"
        Path(self.output_dir).mkdir(exist_ok=True)
    
    def style_1_classic(self, img):
        """Classic cartoon style - your original approach"""
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        gray_blur = cv2.medianBlur(gray, 5)
        edges = cv2.adaptiveThreshold(gray_blur, 255, cv2.ADAPTIVE_THRESH_MEAN_C,
                                    cv2.THRESH_BINARY, 9, 9)
        color_smooth = cv2.bilateralFilter(img, 9, 250, 250)
        cartoon = cv2.bitwise_and(color_smooth, color_smooth, mask=edges)
        return cartoon
    
    def style_2_enhanced(self, img):
        """Enhanced cartoon with stronger edges"""
        smooth = img.copy()
        for _ in range(3):
            smooth = cv2.bilateralFilter(smooth, 9, 80, 80)
        
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        gray_blur = cv2.medianBlur(gray, 7)
        edges = cv2.adaptiveThreshold(gray_blur, 255, cv2.ADAPTIVE_THRESH_MEAN_C,
                                    cv2.THRESH_BINARY, 7, 7)
        
        kernel = np.ones((2,2), np.uint8)
        edges = cv2.dilate(edges, kernel, iterations=1)
        edges = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
        cartoon = cv2.bitwise_and(smooth, edges)
        return cartoon
    
    def style_3_watercolor(self, img):
        """Watercolor painting effect"""
        data = img.reshape((-1, 3))
        data = np.float32(data)
        
        criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
        k = 8
        _, labels, centers = cv2.kmeans(data, k, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS)
        
        centers = np.uint8(centers)
        segmented_data = centers[labels.flatten()]
        segmented_img = segmented_data.reshape(img.shape)
        
        smooth = cv2.bilateralFilter(segmented_img, 15, 80, 80)
        
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        edges = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C,
                                    cv2.THRESH_BINARY, 9, 10)
        edges = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
        
        cartoon = cv2.bitwise_and(smooth, edges)
        return cartoon
    
    def style_4_anime(self, img):
        """Anime-style cartoon"""
        smooth = cv2.bilateralFilter(img, 15, 200, 200)
        smooth = cv2.bilateralFilter(smooth, 15, 200, 200)
        
        gray = cv2.cvtColor(smooth, cv2.COLOR_BGR2GRAY)
        edges = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C,
                                    cv2.THRESH_BINARY, 9, 8)
        
        kernel = np.ones((2,2), np.uint8)
        edges = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel)
        edges = cv2.morphologyEx(edges, cv2.MORPH_OPEN, kernel)
        
        cartoon = cv2.bitwise_and(smooth, smooth, mask=edges)
        return cartoon
    
    def process_all_styles(self, image_path):
        """Apply all cartoon styles to an image"""
        img = cv2.imread(image_path)
        if img is None:
            print(f"Could not load image: {image_path}")
            return
        
        input_name = Path(image_path).stem
        
        styles = {
            "classic": self.style_1_classic,
            "enhanced": self.style_2_enhanced,
            "watercolor": self.style_3_watercolor,
            "anime": self.style_4_anime
        }
        
        results = {}
        for style_name, style_func in styles.items():
            print(f"  - Applying {style_name} style...")
            cartoon = style_func(img)
            output_path = f"{self.output_dir}/{input_name}_{style_name}.jpg"
            cv2.imwrite(output_path, cartoon)
            results[style_name] = cartoon
            print(f"    ✓ Saved: {output_path}")
        
        # Create comparison image
        self.create_comparison(img, results, input_name)
        return results
    
    def create_comparison(self, original, results, name):
        """Create a comparison grid of all styles"""
        height, width = 200, 300
        original_resized = cv2.resize(original, (width, height))
        
        # Create 2x3 grid
        row1 = [original_resized, cv2.resize(results["classic"], (width, height))]
        row2 = [cv2.resize(results["enhanced"], (width, height)), 
                cv2.resize(results["watercolor"], (width, height))]
        row3 = [cv2.resize(results["anime"], (width, height)), 
                np.zeros((height, width, 3), dtype=np.uint8)]
        
        # Add labels
        labels = ["Original", "Classic", "Enhanced", "Watercolor", "Anime", ""]
        for i, (row, label_pair) in enumerate(zip([row1, row2, row3], 
                                                 [labels[0:2], labels[2:4], labels[4:6]])):
            for j, (img, label) in enumerate(zip(row, label_pair)):
                if label:
                    cv2.putText(img, label, (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 
                              0.6, (0, 255, 0), 2)
        
        # Combine rows
        top_row = np.hstack(row1)
        middle_row = np.hstack(row2)
        bottom_row = np.hstack(row3)
        comparison = np.vstack([top_row, middle_row, bottom_row])
        
        # Save comparison
        comparison_path = f"{self.output_dir}/{name}_all_styles.jpg"
        cv2.imwrite(comparison_path, comparison)
        print(f"    ✓ Style comparison saved: {comparison_path}")

def main():
    print("🎨 Advanced Cartoonizer - Multiple Styles Demo")
    print("=" * 50)
    
    cartoonizer = AdvancedCartoonizer()
    
    # Use the sample image we created
    image_path = "sample_input.jpg"
    if Path(image_path).exists():
        print(f"Processing image: {image_path}")
        cartoonizer.process_all_styles(image_path)
        print("\n🎉 All styles applied successfully!")
        print("Check the 'output' folder for results!")
    else:
        print("Sample image not found. Run headless_demo.py first!")

if __name__ == "__main__":
    main()
