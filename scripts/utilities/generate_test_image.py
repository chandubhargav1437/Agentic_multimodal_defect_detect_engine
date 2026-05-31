"""
Generate a realistic wafer defect test image
"""
import numpy as np
import cv2
from pathlib import Path

def generate_wafer_defect_image(output_path: str = "test_wafer_defect.jpg"):
    """Generate a realistic wafer defect image with center defect pattern"""
    
    # Create a 1024x1024 image (simulating wafer)
    img_size = 1024
    img = np.ones((img_size, img_size, 3), dtype=np.uint8) * 200  # Light gray background
    
    # Draw wafer circle (300mm wafer)
    center = (img_size // 2, img_size // 2)
    wafer_radius = 480
    cv2.circle(img, center, wafer_radius, (220, 220, 220), -1)  # Wafer surface
    cv2.circle(img, center, wafer_radius, (150, 150, 150), 3)   # Wafer edge
    
    # Add wafer texture (grid pattern for dies)
    die_size = 40
    for x in range(center[0] - wafer_radius + 20, center[0] + wafer_radius - 20, die_size):
        for y in range(center[1] - wafer_radius + 20, center[1] + wafer_radius - 20, die_size):
            # Check if die is within wafer circle
            dist = np.sqrt((x - center[0])**2 + (y - center[1])**2)
            if dist < wafer_radius - 20:
                cv2.rectangle(img, (x, y), (x + die_size - 2, y + die_size - 2), 
                            (200, 200, 200), 1)
    
    # Add center defect pattern (concentrated defects in center)
    np.random.seed(42)
    num_defects = 50
    
    print(f"Generating {num_defects} defects in center pattern...")
    
    for i in range(num_defects):
        # Center-biased random position (Gaussian distribution)
        angle = np.random.uniform(0, 2 * np.pi)
        radius = np.random.normal(0, 80)  # Concentrated in center
        radius = abs(radius)  # Ensure positive
        
        x = int(center[0] + radius * np.cos(angle))
        y = int(center[1] + radius * np.sin(angle))
        
        # Ensure defect is within wafer
        dist = np.sqrt((x - center[0])**2 + (y - center[1])**2)
        if dist < wafer_radius - 20:
            # Random defect type
            defect_type = np.random.choice(['particle', 'scratch', 'void'])
            
            if defect_type == 'particle':
                # Circular particle defect
                size = np.random.randint(3, 8)
                color = (50, 50, 50)  # Dark particle
                cv2.circle(img, (x, y), size, color, -1)
                # Add slight glow
                cv2.circle(img, (x, y), size + 2, (100, 100, 100), 1)
                
            elif defect_type == 'scratch':
                # Linear scratch
                length = np.random.randint(10, 25)
                angle_scratch = np.random.uniform(0, 2 * np.pi)
                x2 = int(x + length * np.cos(angle_scratch))
                y2 = int(y + length * np.sin(angle_scratch))
                cv2.line(img, (x, y), (x2, y2), (80, 80, 80), 2)
                
            else:  # void
                # Irregular void
                size = np.random.randint(4, 10)
                pts = []
                for _ in range(6):
                    angle_pt = np.random.uniform(0, 2 * np.pi)
                    r = np.random.randint(size - 2, size + 2)
                    pts.append([
                        int(x + r * np.cos(angle_pt)),
                        int(y + r * np.sin(angle_pt))
                    ])
                pts = np.array(pts, dtype=np.int32)
                cv2.fillPoly(img, [pts], (60, 60, 60))
    
    # Add some edge defects for contrast
    print("Adding edge defects...")
    for i in range(10):
        angle = np.random.uniform(0, 2 * np.pi)
        radius = wafer_radius - np.random.randint(20, 60)
        x = int(center[0] + radius * np.cos(angle))
        y = int(center[1] + radius * np.sin(angle))
        
        size = np.random.randint(3, 6)
        cv2.circle(img, (x, y), size, (70, 70, 70), -1)
    
    # Add wafer notch (flat edge at bottom)
    notch_width = 60
    notch_y = center[1] + wafer_radius - 10
    cv2.rectangle(img, 
                 (center[0] - notch_width // 2, notch_y),
                 (center[0] + notch_width // 2, notch_y + 20),
                 (200, 200, 200), -1)
    
    # Add some realistic noise
    noise = np.random.normal(0, 3, img.shape).astype(np.int16)
    img = np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    
    # Add slight blur for realism
    img = cv2.GaussianBlur(img, (3, 3), 0.5)
    
    # Add text annotation
    cv2.putText(img, "Wafer ID: W12345-67", (20, 40), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (100, 100, 100), 2)
    cv2.putText(img, "300mm Wafer - Center Defect Pattern", (20, 80), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (100, 100, 100), 2)
    cv2.putText(img, f"Defects: {num_defects} (center) + 10 (edge)", (20, 120), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (100, 100, 100), 2)
    
    # Save image
    cv2.imwrite(output_path, img)
    print(f"\n✓ Test wafer defect image generated: {output_path}")
    print(f"  - Image size: {img_size}x{img_size}")
    print(f"  - Wafer diameter: 300mm (simulated)")
    print(f"  - Defect pattern: Center concentration")
    print(f"  - Total defects: {num_defects + 10}")
    print(f"  - Defect types: Particles, scratches, voids")
    print(f"\nYou can now upload this image to: http://127.0.0.1:7860")
    
    return output_path


def generate_multiple_test_images():
    """Generate multiple test images with different defect patterns"""
    
    output_dir = Path("test_images")
    output_dir.mkdir(exist_ok=True)
    
    patterns = [
        ("center", "Center defect pattern"),
        ("edge", "Edge defect pattern"),
        ("scratch", "Scratch pattern"),
        ("random", "Random defect pattern"),
    ]
    
    for pattern_name, description in patterns:
        print(f"\n{'='*60}")
        print(f"Generating {description}...")
        print('='*60)
        
        output_path = output_dir / f"test_wafer_{pattern_name}.jpg"
        
        if pattern_name == "center":
            generate_wafer_defect_image(str(output_path))
        elif pattern_name == "edge":
            generate_edge_defect_image(str(output_path))
        elif pattern_name == "scratch":
            generate_scratch_defect_image(str(output_path))
        else:  # random
            generate_random_defect_image(str(output_path))
    
    print(f"\n{'='*60}")
    print(f"✓ All test images generated in: {output_dir}")
    print('='*60)


def generate_edge_defect_image(output_path: str):
    """Generate wafer with edge defects"""
    img_size = 1024
    img = np.ones((img_size, img_size, 3), dtype=np.uint8) * 200
    center = (img_size // 2, img_size // 2)
    wafer_radius = 480
    
    # Draw wafer
    cv2.circle(img, center, wafer_radius, (220, 220, 220), -1)
    cv2.circle(img, center, wafer_radius, (150, 150, 150), 3)
    
    # Add edge defects
    np.random.seed(43)
    for i in range(60):
        angle = np.random.uniform(0, 2 * np.pi)
        radius = wafer_radius - np.random.randint(10, 80)
        x = int(center[0] + radius * np.cos(angle))
        y = int(center[1] + radius * np.sin(angle))
        size = np.random.randint(3, 7)
        cv2.circle(img, (x, y), size, (60, 60, 60), -1)
    
    cv2.putText(img, "Edge Defect Pattern - 60 defects", (20, 40), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (100, 100, 100), 2)
    cv2.imwrite(output_path, img)
    print(f"✓ Edge defect image: {output_path}")


def generate_scratch_defect_image(output_path: str):
    """Generate wafer with scratch pattern"""
    img_size = 1024
    img = np.ones((img_size, img_size, 3), dtype=np.uint8) * 200
    center = (img_size // 2, img_size // 2)
    wafer_radius = 480
    
    # Draw wafer
    cv2.circle(img, center, wafer_radius, (220, 220, 220), -1)
    cv2.circle(img, center, wafer_radius, (150, 150, 150), 3)
    
    # Add scratch pattern
    np.random.seed(44)
    for i in range(15):
        angle = np.random.uniform(0, 2 * np.pi)
        start_radius = np.random.randint(50, 300)
        x1 = int(center[0] + start_radius * np.cos(angle))
        y1 = int(center[1] + start_radius * np.sin(angle))
        
        length = np.random.randint(100, 300)
        x2 = int(x1 + length * np.cos(angle))
        y2 = int(y1 + length * np.sin(angle))
        
        cv2.line(img, (x1, y1), (x2, y2), (70, 70, 70), 3)
    
    cv2.putText(img, "Scratch Pattern - 15 scratches", (20, 40), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (100, 100, 100), 2)
    cv2.imwrite(output_path, img)
    print(f"✓ Scratch pattern image: {output_path}")


def generate_random_defect_image(output_path: str):
    """Generate wafer with random defects"""
    img_size = 1024
    img = np.ones((img_size, img_size, 3), dtype=np.uint8) * 200
    center = (img_size // 2, img_size // 2)
    wafer_radius = 480
    
    # Draw wafer
    cv2.circle(img, center, wafer_radius, (220, 220, 220), -1)
    cv2.circle(img, center, wafer_radius, (150, 150, 150), 3)
    
    # Add random defects
    np.random.seed(45)
    for i in range(80):
        angle = np.random.uniform(0, 2 * np.pi)
        radius = np.random.uniform(0, wafer_radius - 30)
        x = int(center[0] + radius * np.cos(angle))
        y = int(center[1] + radius * np.sin(angle))
        size = np.random.randint(3, 8)
        cv2.circle(img, (x, y), size, (60, 60, 60), -1)
    
    cv2.putText(img, "Random Defect Pattern - 80 defects", (20, 40), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (100, 100, 100), 2)
    cv2.imwrite(output_path, img)
    print(f"✓ Random defect image: {output_path}")


if __name__ == "__main__":
    print("╔══════════════════════════════════════════════════════════════════════════════╗")
    print("║                                                                              ║")
    print("║                  Wafer Defect Test Image Generator                          ║")
    print("║                                                                              ║")
    print("╚══════════════════════════════════════════════════════════════════════════════╝")
    print()
    
    # Generate single test image
    generate_wafer_defect_image("test_wafer_defect.jpg")
    
    # Optionally generate multiple patterns
    print("\n" + "="*60)
    print("Generating additional test images with different patterns...")
    print("="*60)
    generate_multiple_test_images()
    
    print("\n" + "="*60)
    print("✓ All test images ready!")
    print("="*60)
    print("\nUpload any of these images to: http://127.0.0.1:7860")
