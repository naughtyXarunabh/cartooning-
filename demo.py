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
    # Convert to grayscale for edge detection
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Apply median blur to remove noise
    gray_blur = cv2.medianBlur(gray, 5)
    
    # Use adaptive thresholding to detect edges
    edges = cv2.adaptiveThreshold(gray_blur, 255, cv2.ADAPTIVE_THRESH_MEAN_C,
                                cv2.THRESH_BINARY, 9, 9)
    
    # Apply bilateral filter to smooth the image while preserving edges
    color_smooth = cv2.bilateralFilter(img, 9, 250, 250)
    
    # Combine the smoothed image with edges to produce cartoon effect
    cartoon = cv2.bitwise_and(color_smooth, color_smooth, mask=edges)
    
    return cartoon, edges, color_smooth

def main():
    print("Image Cartoonizer Demo")
    print("=" * 30)
    
    # Option 1: Use sample image
    print("1. Creating sample image...")
    sample_img = create_sample_image()
    cv2.imwrite("sample_input.jpg", sample_img)
    print("Sample image saved as 'sample_input.jpg'")
    
    # Option 2: Try to load user image
    try:
        user_img = cv2.imread("test_image.jpg")  # User can place their image here
        if user_img is not None:
            print("2. Found 'test_image.jpg', using it for demo")
            img = user_img
        else:
            print("2. No 'test_image.jpg' found, using sample image")
            img = sample_img
    except:
        print("2. Using sample image")
        img = sample_img
    
    # Apply cartoonization
    print("3. Applying cartoon effect...")
    cartoon, edges, smooth = cartoonize_image(img)
    
    # Save results
    cv2.imwrite("output_cartoon.jpg", cartoon)
    cv2.imwrite("output_edges.jpg", edges)
    cv2.imwrite("output_smooth.jpg", smooth)
    
    print("4. Results saved:")
    print("   - output_cartoon.jpg (final cartoon)")
    print("   - output_edges.jpg (detected edges)")
    print("   - output_smooth.jpg (smoothed image)")
    
    # Display results
    print("5. Displaying results (press any key to close)")
    
    # Resize for display if needed
    height, width = img.shape[:2]
    if width > 800:
        scale = 800 / width
        new_width = int(width * scale)
        new_height = int(height * scale)
        
        img = cv2.resize(img, (new_width, new_height))
        cartoon = cv2.resize(cartoon, (new_width, new_height))
        edges = cv2.resize(edges, (new_width, new_height))
        smooth = cv2.resize(smooth, (new_width, new_height))
    
    # Create comparison
    edges_colored = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
    
    # Arrange in 2x2 grid
    top_row = np.hstack([img, smooth])
    bottom_row = np.hstack([edges_colored, cartoon])
    comparison = np.vstack([top_row, bottom_row])
    
    # Add labels
    cv2.putText(comparison, "Original", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    cv2.putText(comparison, "Smoothed", (img.shape[1] + 10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    cv2.putText(comparison, "Edges", (10, img.shape[0] + 60), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    cv2.putText(comparison, "Cartoon", (img.shape[1] + 10, img.shape[0] + 60), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    
    cv2.imshow("Cartoonization Demo", comparison)
    cv2.waitKey(0)
    cv2.destroyAllWindows()
    
    print("Demo completed!")

if __name__ == "__main__":
    main()
