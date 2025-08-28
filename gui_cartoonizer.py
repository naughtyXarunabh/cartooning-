import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import cv2
import numpy as np
from PIL import Image, ImageTk
from pathlib import Path

class CartoonGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Image Cartoonizer")
        self.root.geometry("1000x700")
        
        self.original_image = None
        self.cartoon_image = None
        self.current_params = {
            'blur': 5,
            'threshold_block': 9,
            'threshold_c': 9,
            'bilateral_d': 9,
            'bilateral_color': 250,
            'bilateral_space': 250
        }
        
        self.setup_ui()
    
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Control panel
        control_frame = ttk.LabelFrame(main_frame, text="Controls", padding=10)
        control_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        # Load image button
        ttk.Button(control_frame, text="Load Image", 
                  command=self.load_image).pack(pady=5, fill=tk.X)
        
        # Parameters
        self.create_parameter_controls(control_frame)
        
        # Process button
        ttk.Button(control_frame, text="Apply Cartoon Effect", 
                  command=self.apply_cartoon).pack(pady=10, fill=tk.X)
        
        # Save button
        ttk.Button(control_frame, text="Save Result", 
                  command=self.save_image).pack(pady=5, fill=tk.X)
        
        # Image display frame
        image_frame = ttk.Frame(main_frame)
        image_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Original image label
        ttk.Label(image_frame, text="Original").pack()
        self.original_label = ttk.Label(image_frame)
        self.original_label.pack(pady=5)
        
        # Cartoon image label
        ttk.Label(image_frame, text="Cartoon").pack()
        self.cartoon_label = ttk.Label(image_frame)
        self.cartoon_label.pack(pady=5)
    
    def create_parameter_controls(self, parent):
        # Blur value
        ttk.Label(parent, text="Blur Value:").pack(anchor=tk.W)
        self.blur_var = tk.IntVar(value=5)
        blur_scale = ttk.Scale(parent, from_=1, to=15, orient=tk.HORIZONTAL,
                              variable=self.blur_var, command=self.update_params)
        blur_scale.pack(fill=tk.X, pady=2)
        
        # Threshold block size
        ttk.Label(parent, text="Threshold Block Size:").pack(anchor=tk.W)
        self.threshold_block_var = tk.IntVar(value=9)
        threshold_scale = ttk.Scale(parent, from_=3, to=21, orient=tk.HORIZONTAL,
                                   variable=self.threshold_block_var, command=self.update_params)
        threshold_scale.pack(fill=tk.X, pady=2)
        
        # Threshold C
        ttk.Label(parent, text="Threshold C:").pack(anchor=tk.W)
        self.threshold_c_var = tk.IntVar(value=9)
        threshold_c_scale = ttk.Scale(parent, from_=1, to=20, orient=tk.HORIZONTAL,
                                     variable=self.threshold_c_var, command=self.update_params)
        threshold_c_scale.pack(fill=tk.X, pady=2)
        
        # Bilateral filter diameter
        ttk.Label(parent, text="Bilateral Diameter:").pack(anchor=tk.W)
        self.bilateral_d_var = tk.IntVar(value=9)
        bilateral_d_scale = ttk.Scale(parent, from_=5, to=25, orient=tk.HORIZONTAL,
                                     variable=self.bilateral_d_var, command=self.update_params)
        bilateral_d_scale.pack(fill=tk.X, pady=2)
        
        # Bilateral sigma color
        ttk.Label(parent, text="Bilateral Sigma Color:").pack(anchor=tk.W)
        self.bilateral_color_var = tk.IntVar(value=250)
        bilateral_color_scale = ttk.Scale(parent, from_=50, to=500, orient=tk.HORIZONTAL,
                                         variable=self.bilateral_color_var, command=self.update_params)
        bilateral_color_scale.pack(fill=tk.X, pady=2)
        
        # Real-time update checkbox
        self.realtime_var = tk.BooleanVar()
        ttk.Checkbutton(parent, text="Real-time Update", 
                       variable=self.realtime_var).pack(pady=10)
    
    def update_params(self, event=None):
        self.current_params = {
            'blur': self.blur_var.get(),
            'threshold_block': self.threshold_block_var.get(),
            'threshold_c': self.threshold_c_var.get(),
            'bilateral_d': self.bilateral_d_var.get(),
            'bilateral_color': self.bilateral_color_var.get(),
            'bilateral_space': self.bilateral_color_var.get()
        }
        
        if self.realtime_var.get() and self.original_image is not None:
            self.apply_cartoon()
    
    def load_image(self):
        file_path = filedialog.askopenfilename(
            title="Select Image",
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff")]
        )
        
        if file_path:
            self.original_image = cv2.imread(file_path)
            if self.original_image is not None:
                self.display_original()
            else:
                messagebox.showerror("Error", "Could not load image")
    
    def display_original(self):
        if self.original_image is not None:
            # Resize for display
            display_img = self.resize_for_display(self.original_image)
            
            # Convert BGR to RGB for PIL
            rgb_img = cv2.cvtColor(display_img, cv2.COLOR_BGR2RGB)
            pil_img = Image.fromarray(rgb_img)
            photo = ImageTk.PhotoImage(pil_img)
            
            self.original_label.configure(image=photo)
            self.original_label.image = photo
    
    def resize_for_display(self, img, max_size=300):
        height, width = img.shape[:2]
        if max(height, width) > max_size:
            scale = max_size / max(height, width)
            new_width = int(width * scale)
            new_height = int(height * scale)
            return cv2.resize(img, (new_width, new_height))
        return img
    
    def apply_cartoon(self):
        if self.original_image is None:
            messagebox.showwarning("Warning", "Please load an image first")
            return
        
        try:
            # Apply cartoonization
            img = self.original_image.copy()
            
            # Ensure odd values for certain parameters
            blur_val = self.current_params['blur']
            if blur_val % 2 == 0:
                blur_val += 1
            
            threshold_block = self.current_params['threshold_block']
            if threshold_block % 2 == 0:
                threshold_block += 1
            
            # Convert to grayscale and blur
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            gray_blur = cv2.medianBlur(gray, blur_val)
            
            # Create edges
            edges = cv2.adaptiveThreshold(gray_blur, 255, cv2.ADAPTIVE_THRESH_MEAN_C,
                                        cv2.THRESH_BINARY, threshold_block, 
                                        self.current_params['threshold_c'])
            
            # Smooth color
            color_smooth = cv2.bilateralFilter(img, self.current_params['bilateral_d'],
                                             self.current_params['bilateral_color'],
                                             self.current_params['bilateral_space'])
            
            # Combine
            self.cartoon_image = cv2.bitwise_and(color_smooth, color_smooth, mask=edges)
            
            # Display result
            self.display_cartoon()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error applying cartoon effect: {str(e)}")
    
    def display_cartoon(self):
        if self.cartoon_image is not None:
            # Resize for display
            display_img = self.resize_for_display(self.cartoon_image)
            
            # Convert BGR to RGB for PIL
            rgb_img = cv2.cvtColor(display_img, cv2.COLOR_BGR2RGB)
            pil_img = Image.fromarray(rgb_img)
            photo = ImageTk.PhotoImage(pil_img)
            
            self.cartoon_label.configure(image=photo)
            self.cartoon_label.image = photo
    
    def save_image(self):
        if self.cartoon_image is None:
            messagebox.showwarning("Warning", "No cartoon image to save")
            return
        
        file_path = filedialog.asksaveasfilename(
            title="Save Cartoon Image",
            defaultextension=".jpg",
            filetypes=[("JPEG files", "*.jpg"), ("PNG files", "*.png")]
        )
        
        if file_path:
            cv2.imwrite(file_path, self.cartoon_image)
            messagebox.showinfo("Success", f"Image saved to {file_path}")

def main():
    root = tk.Tk()
    app = CartoonGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
