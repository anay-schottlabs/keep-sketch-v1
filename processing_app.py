from guizero import App, Picture, Box, Text, PushButton
import os
from rembg import remove
from ai import process_image_with_ai, generate_fortune, image_prompt, image_negative_prompt, fortune_prompt
from display_app import launchDisplayApp
from typing import Callable

def remove_background(filename: str) -> str:
    """Remove background from image using rembg and overwrite the same file path as PNG"""
    # Ensure output uses a single, consistent file: captured_image.png
    if filename.lower().endswith('.png'):
        bg_removed_filename = filename
    else:
        base = filename.rsplit('.', 1)[0]
        bg_removed_filename = f"{base}.png"
    
    print("---------------------------------------")
    print("Removing background...")
    print("---------------------------------------")
    
    # Read the original image
    with open(filename, 'rb') as input_file:
        input_data = input_file.read()
    
    # Remove background
    output_data = remove(input_data)
    
    # Save the background-removed image (overwrite the unified filename)
    with open(bg_removed_filename, 'wb') as output_file:
        output_file.write(output_data)
    
    print("Background removal completed!")
    return bg_removed_filename

def launchProcessingApp(filename: str, gender: str, race: str, launch_camera_app: Callable[[], None]) -> None:
    """Launch the image display application with a filename"""
    # Check if file exists
    if not os.path.exists(filename):
        print(f"Error: Image file not found: {filename}")
        return
    
    # Remove background first
    try:
        bg_removed_filename = remove_background(filename)
    except Exception as e:
        print(f"Error removing background: {e}")
        return
    
    # Process image with AI before creating the app
    print("---------------------------------------")
    print("Starting AI processing...")
    print("---------------------------------------")
    try:
        process_image_with_ai(bg_removed_filename, image_prompt(race, gender), image_negative_prompt)
        print("---------------------------------------")
        print("AI processing completed successfully!")
        print("---------------------------------------")
    except Exception as e:
        print(f"Error processing image: {e}")
        return
    
    # Generate fortune based on the processed image
    print("---------------------------------------")
    print("Generating fortune...")
    print("---------------------------------------")
    try:
        fortune = generate_fortune(bg_removed_filename, fortune_prompt)

        # If fortune starts or ends with ' or ", remove it
        if fortune[0] == "'" or fortune[0] == '"':
            fortune = fortune[1:]
        if fortune[-1] == "'" or fortune[-1] == '"':
            fortune = fortune[:-1]

        print("---------------------------------------")
        print("Fortune generation completed!")
        print("---------------------------------------")
    except Exception as e:
        print(f"Error generating fortune: {e}")
        fortune = "Unable to generate fortune at this time."
    
    # Create guizero app
    app = App(title="Processing App", width=800, height=600)
    
    # Create main box for centered display
    main_box = Box(app, layout="vertical")
    
    # Display the finalized AI-processed image in the center
    Picture(main_box, image=bg_removed_filename, width=500, height=500, align="top")
    
    # Display the generated compliment and fortune one two separate lines
    Text(main_box, text=fortune, size=12, font="Arial", color="black")

    # Button to open the Display App; close this app first
    def open_display():
        app.destroy()
        launchDisplayApp(
            fortune=fortune,
            launch_camera_app=launch_camera_app
        )

    def regenerate():
        app.destroy()
        launchProcessingApp(
            filename=filename,
            gender=gender,
            race=race,
            launch_camera_app=launch_camera_app
        )
    
    PushButton(main_box, text="Open Display App", command=open_display)
    PushButton(main_box, text="Regenerate", command=regenerate)
    
    # Run the app
    app.display()
