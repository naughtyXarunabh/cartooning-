import cv2

def main():
    print("🎨 Testing Original Implementation")
    print("=" * 40)
    
    # Your exact original code
    img = cv2.imread("sample_input.jpg")
    if img is None:
        print("Image not found")
        exit()

    print("✓ Image loaded successfully")
    print(f"  Image shape: {img.shape}")

    # Prep grayscale & blur
    print("✓ Converting to grayscale and applying blur...")
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    g = cv2.medianBlur(g, 5)

    # Edges
    print("✓ Detecting edges...")
    e = cv2.adaptiveThreshold(g, 255, cv2.ADAPTIVE_THRESH_MEAN_C,
                              cv2.THRESH_BINARY, 9, 9)

    # Smooth color
    print("✓ Applying bilateral filter...")
    c = cv2.bilateralFilter(img, 9, 250, 250)

    # Combine
    print("✓ Combining for cartoon effect...")
    cartoon = cv2.bitwise_and(c, c, mask=e)

    # Save results
    cv2.imwrite("original_cartoon_output.jpg", cartoon)
    print("✓ Cartoon saved as 'original_cartoon_output.jpg'")
    
    print("\n🎉 Original implementation test completed!")

if __name__ == "__main__":
    main()
