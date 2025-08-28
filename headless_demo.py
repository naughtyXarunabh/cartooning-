import cv2
import numpy as np

def create_sample_image():
    """Create a sample image for demonstration"""
    # Create a simple test image with shapes and colors
    img = np.zeros((400, 600, 3), dtype=np.uint8)
    
    # Background gradient
    for i in range(400):
        img[i, :] = [50 + i//4, 100 + i//8, 150 + i//6]
    
    # Add some shapes
    cv2.rectangle(img, (50, 50), (200, 150), (0, 255, 0), -1)
    cv2.circle(img, (400, 200), 80, (255, 0, 0), -1)
    cv2.ellipse(img, (300, 100), (60, 40), 45, 0, 360, (0, 0, 255), -1)
    
    # Add some text
    cv2.putText(img, "DEMO IMAGE", (150, 300), cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 3)
    
    return img

def cartoonize_image(img):
    """Your original cartoonization function"""
    print("  - Converting to grayscale...")
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    print("  - Applying median blur...")
    gray_blur = cv2.medianBlur(gray, 5)
    
    print("  - Detecting edges with adaptive threshold...")
    edges = cv2.adaptiveThreshold(gray_blur, 255, cv2.ADAPTIVE_THRESH_MEAN_C,
                                cv2.THRESH_BINARY, 9, 9)
    
    print("  - Applying bilateral filter for smoothing...")
    color_smooth = cv2.bilateralFilter(img, 9, 250, 250)
    
    print("  - Combining edges with smoothed image...")
    cartoon = cv2.bitwise_and(color_smooth, color_smooth, mask=edges)
    
    return cartoon, edges, color_smooth

def main():
    print("🎨 Image Cartoonizer Demo (Headless Mode)")
    print("=" * 50)
    
    # Create sample image
    print("1. Creating sample image...")
    sample_img = create_sample_image()
    cv2.imwrite("sample_input.jpg", sample_img)
    print("   ✓ Sample image saved as 'sample_input.jpg'")
    
    # Apply cartoonization
    print("\n2. Applying cartoon effect...")
    cartoon, edges, smooth = cartoonize_image(sample_img)
    
    # Save results
    print("\n3. Saving results...")
    cv2.imwrite("output_cartoon.jpg", cartoon)
    cv2.imwrite("output_edges.jpg", edges)
    cv2.imwrite("output_smooth.jpg", smooth)
    
    print("   ✓ output_cartoon.jpg (final cartoon)")
    print("   ✓ output_edges.jpg (detected edges)")
    print("   ✓ output_smooth.jpg (smoothed image)")
    
    # Create comparison image
    print("\n4. Creating comparison image...")
    
    # Convert edges to 3-channel for comparison
    edges_colored = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
    
    # Arrange in 2x2 grid
    top_row = np.hstack([sample_img, smooth])
    bottom_row = np.hstack([edges_colored, cartoon])
    comparison = np.vstack([top_row, bottom_row])
    
    # Add labels
    cv2.putText(comparison, "Original", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    cv2.putText(comparison, "Smoothed", (sample_img.shape[1] + 10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    cv2.putText(comparison, "Edges", (10, sample_img.shape[0] + 60), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    cv2.putText(comparison, "Cartoon", (sample_img.shape[1] + 10, sample_img.shape[0] + 60), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    
    cv2.imwrite("comparison_grid.jpg", comparison)
    print("   ✓ comparison_grid.jpg (side-by-side comparison)")
    
    # Print image statistics
    print("\n5. Processing Statistics:")
    print(f"   - Original image size: {sample_img.shape}")
    print(f"   - Unique colors in original: {len(np.unique(sample_img.reshape(-1, sample_img.shape[2]), axis=0))}")
    print(f"   - Unique colors in cartoon: {len(np.unique(cartoon.reshape(-1, cartoon.shape[2]), axis=0))}")
    print(f"   - Edge pixels detected: {np.sum(edges == 255)}")
    print(f"   - Non-edge pixels: {np.sum(edges == 0)}")
    
    print("\n🎉 Demo completed successfully!")
    print("Check the generated images to see the cartoon effect!")

if __name__ == "__main__":
    main()
