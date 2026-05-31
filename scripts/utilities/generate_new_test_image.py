"""
Generate a new test wafer image with clearly visible defects.
"""

import numpy as np
from PIL import Image, ImageDraw
import random

def generate_wafer_with_defects():
    """Generate a realistic wafer image with various defect types."""
    
    # Create base image (light gray wafer)
    size = 1024
    img = Image.new('RGB', (size, size), color=(220, 220, 220))
    draw = ImageDraw.Draw(img)
    
    # Draw wafer circle
    center = size // 2
    radius = int(size * 0.45)
    draw.ellipse([center - radius, center - radius, 
                  center + radius, center + radius], 
                 fill=(210, 210, 210), outline=(150, 150, 150), width=3)
    
    # Draw grid pattern (typical for wafers)
    grid_spacing = 40
    for i in range(0, size, grid_spacing):
        # Vertical lines
        draw.line([(i, center - radius), (i, center + radius)], 
                 fill=(200, 200, 200), width=1)
        # Horizontal lines
        draw.line([(center - radius, i), (center + radius, i)], 
                 fill=(200, 200, 200), width=1)
    
    # Convert to numpy for defect generation
    img_array = np.array(img)
    
    print("Generating defects...")
    
    # 1. Generate particle defects (dark spots)
    num_particles = 80
    for i in range(num_particles):
        # Random position within wafer
        angle = random.uniform(0, 2 * np.pi)
        r = random.uniform(0, radius * 0.9)
        x = int(center + r * np.cos(angle))
        y = int(center + r * np.sin(angle))
        
        # Random size
        particle_size = random.randint(3, 12)
        
        # Draw dark particle
        for dx in range(-particle_size, particle_size + 1):
            for dy in range(-particle_size, particle_size + 1):
                if dx*dx + dy*dy <= particle_size*particle_size:
                    px, py = x + dx, y + dy
                    if 0 <= px < size and 0 <= py < size:
                        # Dark spot with some variation
                        darkness = random.randint(30, 80)
                        img_array[py, px] = [darkness, darkness, darkness]
    
    print(f"  Added {num_particles} particles")
    
    # 2. Generate scratch defects (lines)
    num_scratches = 15
    for i in range(num_scratches):
        # Random start position
        angle = random.uniform(0, 2 * np.pi)
        r = random.uniform(0, radius * 0.7)
        x1 = int(center + r * np.cos(angle))
        y1 = int(center + r * np.sin(angle))
        
        # Random direction and length
        scratch_angle = random.uniform(0, 2 * np.pi)
        scratch_length = random.randint(30, 100)
        x2 = int(x1 + scratch_length * np.cos(scratch_angle))
        y2 = int(y1 + scratch_length * np.sin(scratch_angle))
        
        # Draw scratch
        img_pil = Image.fromarray(img_array)
        draw_temp = ImageDraw.Draw(img_pil)
        scratch_darkness = random.randint(40, 90)
        draw_temp.line([(x1, y1), (x2, y2)], 
                      fill=(scratch_darkness, scratch_darkness, scratch_darkness), 
                      width=random.randint(1, 3))
        img_array = np.array(img_pil)
    
    print(f"  Added {num_scratches} scratches")
    
    # 3. Generate void defects (irregular dark regions)
    num_voids = 12
    for i in range(num_voids):
        # Random position
        angle = random.uniform(0, 2 * np.pi)
        r = random.uniform(0, radius * 0.8)
        x = int(center + r * np.cos(angle))
        y = int(center + r * np.sin(angle))
        
        # Random irregular shape
        void_size = random.randint(8, 20)
        for dx in range(-void_size, void_size + 1):
            for dy in range(-void_size, void_size + 1):
                # Irregular shape
                if random.random() < 0.6:
                    px, py = x + dx, y + dy
                    if 0 <= px < size and 0 <= py < size:
                        # Check if within wafer
                        dist_from_center = np.sqrt((px - center)**2 + (py - center)**2)
                        if dist_from_center < radius:
                            darkness = random.randint(20, 70)
                            img_array[py, px] = [darkness, darkness, darkness]
    
    print(f"  Added {num_voids} voids")
    
    # 4. Add a cluster of defects in one area (common defect pattern)
    cluster_x = int(center + radius * 0.3)
    cluster_y = int(center - radius * 0.2)
    cluster_size = 25
    for i in range(cluster_size):
        offset_x = random.randint(-50, 50)
        offset_y = random.randint(-50, 50)
        x = cluster_x + offset_x
        y = cluster_y + offset_y
        
        particle_size = random.randint(4, 10)
        for dx in range(-particle_size, particle_size + 1):
            for dy in range(-particle_size, particle_size + 1):
                if dx*dx + dy*dy <= particle_size*particle_size:
                    px, py = x + dx, y + dy
                    if 0 <= px < size and 0 <= py < size:
                        darkness = random.randint(25, 65)
                        img_array[py, px] = [darkness, darkness, darkness]
    
    print(f"  Added cluster of {cluster_size} defects")
    
    # Convert back to PIL Image
    result_img = Image.fromarray(img_array)
    
    return result_img

# Generate and save
print("=" * 60)
print("GENERATING NEW TEST WAFER IMAGE")
print("=" * 60)
print()

wafer_img = generate_wafer_with_defects()

output_path = "test_wafer_new.jpg"
wafer_img.save(output_path, quality=95)

print()
print("=" * 60)
print(f"✅ Saved to: {output_path}")
print()
print("Expected defects:")
print("  - 80 particles (dark spots)")
print("  - 15 scratches (lines)")
print("  - 12 voids (irregular regions)")
print("  - 25 clustered defects")
print("  - Total: ~132 defects")
print()
print("Upload this image to the app to test detection!")
print("=" * 60)
