import cv2
import numpy as np
import os
from pathlib import Path

class ImageCartoonizer:
    def __init__(self):
        self.output_dir = "output"
        self.create_output_dir()
    
    def create_output_dir(self):
        """Create output directory if it doesn't exist"""
        Path(self.output_dir).mkdir(exist_ok=True)
    
    def cartoonize_image(self, image_path, blur_value=5, threshold_block_size=9, 
                        threshold_c=9, bilateral_d=9, bilateral_sigma_color=250, 
                        bilateral_sigma_space=250):
        """
        Convert image to cartoon style
        
        Args:
            image_path: Path to input image
            blur_value: Median blur kernel size (odd number)
            threshold_block_size: Adaptive threshold block size (odd number)
            threshold_c: Adaptive threshold constant
            bilateral_d: Bilateral filter diameter
            bilateral_sigma_color: Bilateral filter sigma color
            bilateral_sigma_space: Bilateral filter sigma space
        """
        # Read the input image
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError(f"Image not found at path: {image_path}")
        
        print(f"Processing image: {image_path}")
        print(f"Image shape: {img.shape}")
        
        # Step 1: Convert to grayscale for edge detection
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Step 2: Apply median blur to remove noise
        gray_blur = cv2.medianBlur(gray, blur_value)
        
        # Step 3: Use adaptive thresholding to detect edges
        edges = cv2.adaptiveThreshold(gray_blur, 255, cv2.ADAPTIVE_THRESH_MEAN_C,
                                    cv2.THRESH_BINARY, threshold_block_size, threshold_c)
        
        # Step 4: Apply bilateral filter to smooth the image while preserving edges
        color_smooth = cv2.bilateralFilter(img, bilateral_d, bilateral_sigma_color, bilateral_sigma_space)
        
        # Step 5: Combine the smoothed image with edges to produce cartoon effect
        cartoon = cv2.bitwise_and(color_smooth, color_smooth, mask=edges)
        
        return cartoon, edges, color_smooth
    
    def process_single_image(self, image_path, show_steps=True):
        """Process a single image and save results"""
        try:
            cartoon, edges, smooth = self.cartoonize_image(image_path)
            
            # Generate output filename
            input_name = Path(image_path).stem
            cartoon_path = f"{self.output_dir}/{input_name}_cartoon.jpg"
            edges_path = f"{self.output_dir}/{input_name}_edges.jpg"
            smooth_path = f"{self.output_dir}/{input_name}_smooth.jpg"
            
            # Save results
            cv2.imwrite(cartoon_path, cartoon)
            cv2.imwrite(edges_path, edges)
            cv2.imwrite(smooth_path, smooth)
            
            print(f"Cartoon saved: {cartoon_path}")
            
            if show_steps:
                self.display_results(image_path, cartoon, edges, smooth)
            
            return cartoon_path
            
        except Exception as e:
            print(f"Error processing {image_path}: {str(e)}")
            return None
    
    def display_results(self, original_path, cartoon, edges, smooth):
        """Display original and processed images"""
        original = cv2.imread(original_path)
        
        # Resize images for display if too large
        height, width = original.shape[:2]
        if width > 800:
            scale = 800 / width
            new_width = int(width * scale)
            new_height = int(height * scale)
            
            original = cv2.resize(original, (new_width, new_height))
            cartoon = cv2.resize(cartoon, (new_width, new_height))
            edges = cv2.resize(edges, (new_width, new_height))
            smooth = cv2.resize(smooth, (new_width, new_height))
        
        # Convert edges to 3-channel for concatenation
        edges_colored = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
        
        # Create comparison grid
        top_row = np.hstack([original, smooth])
        bottom_row = np.hstack([edges_colored, cartoon])
        comparison = np.vstack([top_row, bottom_row])
        
        # Add labels
        cv2.putText(comparison, "Original", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.putText(comparison, "Smoothed", (original.shape[1] + 10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.putText(comparison, "Edges", (10, original.shape[0] + 60), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.putText(comparison, "Cartoon", (original.shape[1] + 10, original.shape[0] + 60), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        cv2.imshow("Cartoonization Process", comparison)
        cv2.waitKey(0)
        cv2.destroyAllWindows()
    
    def batch_process(self, input_folder):
        """Process all images in a folder"""
        supported_formats = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']
        processed_count = 0
        
        for file_path in Path(input_folder).iterdir():
            if file_path.suffix.lower() in supported_formats:
                result = self.process_single_image(str(file_path), show_steps=False)
                if result:
                    processed_count += 1
        
        print(f"Processed {processed_count} images successfully!")

def main():
    cartoonizer = ImageCartoonizer()
    
    # Example usage
    print("Image Cartoonizer - Choose an option:")
    print("1. Process single image")
    print("2. Batch process folder")
    
    choice = input("Enter choice (1 or 2): ").strip()
    
    if choice == "1":
        image_path = input("Enter image path: ").strip()
        if os.path.exists(image_path):
            cartoonizer.process_single_image(image_path)
        else:
            print("Image file not found!")
    
    elif choice == "2":
        folder_path = input("Enter folder path: ").strip()
        if os.path.exists(folder_path):
            cartoonizer.batch_process(folder_path)
        else:
            print("Folder not found!")
    
    else:
        print("Invalid choice!")

if __name__ == "__main__":
    main()
