# -*- coding: utf-8 -*-
"""
Install Library
"""

# Install OpenCV if not already installed
!pip install opencv-python

# Install Pillow library for image manipulation
!pip install Pillow

"""Videos to frames : Create frame folder"""

import cv2
import os

video_path = '/content/Untitled video - Made with Clipchamp.mp4'
output_folder = 'frames'

# Ensure output folder exists (it should from previous steps)
if not os.path.exists(output_folder):
    os.makedirs(output_folder)

vidcap = cv2.VideoCapture(video_path)

# Check if video opened successfully
if not vidcap.isOpened():
    print(f"Error: Could not open video file {video_path}")
else:
    count = 0
    success = True
    while success:
        success, image = vidcap.read()
        if success:
            output_filename = os.path.join(output_folder, f"frame_{count:04d}.png")
            cv2.imwrite(output_filename, image)  # save frame as PNG file
            count += 1
        else:
            break

    vidcap.release()
    print(f"Extracted {count} frames to the '{output_folder}' directory using OpenCV.")

"""Frame to print complier"""

import os
from PIL import Image, ImageDraw, ImageFont # Import ImageDraw and ImageFont
import glob

input_frames_folder = 'frames'
output_compiled_folder = 'compiled_pages_a4_portrait_bordered' # New folder name for bordered pages
images_per_page = 8 # As requested by the user

# A4 dimensions in pixels at 300 DPI (portrait orientation)
A4_WIDTH_PX = 2480
A4_HEIGHT_PX = 3508

# Define border size for each image within its slot
border_size_pixels = 1 # Example border size, adjust as needed

# Create the output folder if it doesn't exist
if not os.path.exists(output_compiled_folder):
    os.makedirs(output_compiled_folder)
    print(f"Created folder: {output_compiled_folder}/")
else:
    print(f"Folder already exists: {output_compiled_folder}/")

# Get all image files from the frames folder, sorted numerically
frame_files = sorted(glob.glob(os.path.join(input_frames_folder, '*.png')))

if not frame_files:
    print(f"No image files found in '{input_frames_folder}'. Please ensure frames were extracted correctly.")
else:
    print(f"Found {len(frame_files)} frame images.")

    # Define grid layout for 8 images in A4 portrait (2 columns, 4 rows)
    cols = 2
    rows = 5
    page_width = A4_WIDTH_PX
    page_height = A4_HEIGHT_PX

    # Calculate the size of each image slot on the A4 page
    slot_width = page_width // cols
    slot_height = page_height // rows

    print(f"Each compiled page will be {page_width}x{page_height} (A4 Portrait at 300 DPI).")
    print(f"Each image slot (including border) will be approximately {slot_width}x{slot_height}.")
    print(f"Each image will have a {border_size_pixels} pixel black border.")

    # Define font for individual frame numbers
    frame_font_size = 40 # Slightly larger font size for better visibility
    try:
        # Try a common font, or use default if not found
        # Using a font commonly found in Colab environments
        frame_font = ImageFont.truetype("LiberationSans-Regular.ttf", frame_font_size)
    except IOError:
        frame_font = ImageFont.load_default() # Fallback to default font
        # If using load_default, its size is fixed, but it's guaranteed to work
        print("Warning: LiberationSans-Regular.ttf not found, using default font. Font size might not be adjustable.")

    frame_font_color = (0, 0, 0) # Changed to black color for better contrast
    frame_margin = 20 # Margin from the bottom-left corner of the frame

    # Iterate through the frames in batches of `images_per_page`
    for i in range(0, len(frame_files), images_per_page):
        page_frames = frame_files[i : i + images_per_page]

        if not page_frames:
            continue

        # Create a new blank image for the compiled page (A4 size, white background)
        # This white background will be the 'paper' color for printing
        compiled_page = Image.new('RGB', (page_width, page_height), (255, 255, 255)) # White background

        for j, frame_path in enumerate(page_frames):
            try:
                with Image.open(frame_path) as frame_img:
                    original_width, original_height = frame_img.size

                    # Calculate target dimensions for the image *excluding* the border
                    target_img_width = slot_width - (2 * border_size_pixels)
                    target_img_height = slot_height - (2 * border_size_pixels)

                    # Calculate scaling factor to fit within target dimensions while maintaining aspect ratio
                    scale_width = target_img_width / original_width
                    scale_height = target_img_height / original_height
                    scale_factor = min(scale_width, scale_height)

                    new_img_width = int(original_width * scale_factor)
                    new_img_height = int(original_height * scale_factor)

                    # Resize the image using LANCZOS for high quality downsampling
                    resized_img = frame_img.resize((new_img_width, new_img_height), Image.LANCZOS)

                    # Add sequential number (1-8) to the bottom-left corner of the resized individual frame
                    frame_draw = ImageDraw.Draw(resized_img)
                    # Calculate the global frame number
                    global_frame_index = i + j + 1
                    frame_number_text = str(global_frame_index)

                    # Calculate text size to position it correctly on the resized_img
                    text_bbox = frame_draw.textbbox((0,0), frame_number_text, font=frame_font)
                    text_width = text_bbox[2] - text_bbox[0]
                    text_height = text_bbox[3] - text_bbox[1]

                    frame_text_position_x = frame_margin
                    frame_text_position_y = new_img_height - text_height - frame_margin
                    frame_draw.text((frame_text_position_x, frame_text_position_y), frame_number_text, font=frame_font, fill=frame_font_color)

                    # Create a temporary 'slot canvas' with a black background,
                    # which will hold the image and its border
                    slot_canvas = Image.new('RGB', (slot_width, slot_height), (0, 0, 0)) # Black background for the border

                    # Calculate position to paste the resized image *onto the slot_canvas*
                    # (centered within its border area)
                    paste_x_on_slot = (slot_width - new_img_width) // 2
                    paste_y_on_slot = (slot_height - new_img_height) // 2
                    slot_canvas.paste(resized_img, (paste_x_on_slot, paste_y_on_slot))

                    # Calculate position to paste the filled slot_canvas onto the main compiled_page
                    col_idx = j % cols
                    row_idx = j // cols
                    paste_x_on_page = col_idx * slot_width
                    paste_y_on_page = row_idx * slot_height

                    compiled_page.paste(slot_canvas, (paste_x_on_page, paste_y_on_page))

            except Exception as e:
                print(f"Error processing frame {frame_path}: {e}")
                continue

        # Save the compiled page
        page_number_overall = (i // images_per_page) + 1
        output_filename = os.path.join(output_compiled_folder, f"a4_portrait_page_bordered_{page_number_overall:04d}.png")
        compiled_page.save(output_filename)
        print(f"Saved compiled page: {output_filename}")

    print(f"Compilation complete. Compiled pages are in '{output_compiled_folder}'.")

"""Save images as zip"""

import shutil
import os
from google.colab import files

output_folder_to_zip = 'compiled_pages_a4_portrait_bordered'
zip_filename = f'{output_folder_to_zip}.zip'

print(f"Creating zip archive of '{output_folder_to_zip}'...")
shutil.make_archive(output_folder_to_zip, 'zip', output_folder_to_zip)
print(f"Archive '{zip_filename}' created successfully.")

print(f"Downloading '{zip_filename}'...")
files.download(zip_filename)
print("Download initiated.")