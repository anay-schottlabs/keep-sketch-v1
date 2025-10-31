import tkinter as tk
from tkinter import ttk
import cv2
from PIL import Image, ImageTk
import threading
from processing_app import launchProcessingApp

# Constants
CAPTURED_IMAGE_FILENAME = "captured_image.png"

class CameraApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Photo Card App")
        self.root.geometry("800x600")
        
        # Initialize camera
        self.cap = None
        self.camera_running = False
        
        # Create GUI elements
        self.setup_gui()
        
        # Start camera
        self.start_camera()
        
        # Bind window close event
        self.root.protocol("WM_DELETE_WINDOW", self.closeCameraApp)
    
    def setup_gui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # Title label
        title_label = ttk.Label(main_frame, text="Camera Feed", font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, pady=(0, 10))
        
        # Video display frame
        self.video_frame = ttk.Frame(main_frame, relief="sunken", borderwidth=2)
        self.video_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        self.video_frame.columnconfigure(0, weight=1)
        self.video_frame.rowconfigure(0, weight=1)
        
        # Video label for displaying camera feed
        self.video_label = ttk.Label(self.video_frame, text="Initializing camera...", anchor="center")
        self.video_label.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Take Picture button
        self.take_picture_button = ttk.Button(main_frame, text="Take Picture", command=self.takePicture)
        self.take_picture_button.grid(row=2, column=0, pady=10)

        # Model Parameters toggle button
        self.toggle_params_button = ttk.Button(main_frame, text="Model Parameters", command=self.toggle_params)
        self.toggle_params_button.grid(row=3, column=0, pady=(0, 10))

        # Parameters frame (initially hidden)
        self.params_visible = False
        self.params_frame = ttk.Frame(main_frame, padding="8")
        self.params_frame.grid(row=4, column=0, sticky=(tk.W, tk.E))

        # Gender input
        gender_label = ttk.Label(self.params_frame, text="Gender:")
        gender_label.grid(row=0, column=0, padx=(0, 8), pady=(0, 6), sticky=tk.W)
        self.gender_var = tk.StringVar()
        self.gender_entry = ttk.Entry(self.params_frame, textvariable=self.gender_var, width=24)
        self.gender_entry.grid(row=0, column=1, sticky=(tk.W, tk.E))

        # Race input
        race_label = ttk.Label(self.params_frame, text="Race:")
        race_label.grid(row=1, column=0, padx=(0, 8), sticky=tk.W)
        self.race_var = tk.StringVar()
        self.race_entry = ttk.Entry(self.params_frame, textvariable=self.race_var, width=24)
        self.race_entry.grid(row=1, column=1, sticky=(tk.W, tk.E))

        # Hide parameters initially
        self.params_frame.grid_remove()

    def toggle_params(self):
        """Toggle visibility of the model parameters inputs."""
        if self.params_visible:
            self.params_frame.grid_remove()
            self.params_visible = False
        else:
            self.params_frame.grid()
            self.params_visible = True
    
    def start_camera(self):
        """Initialize and start the camera"""
        try:
            # Try to open the default camera (index 0)
            self.cap = cv2.VideoCapture(0)
            
            if not self.cap.isOpened():
                # If default camera fails, try other indices
                for i in range(1, 5):
                    self.cap = cv2.VideoCapture(i)
                    if self.cap.isOpened():
                        break
                
                if not self.cap.isOpened():
                    raise Exception("No camera found")
            
            # Set camera properties
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            
            self.camera_running = True
            
            # Start the video capture thread
            self.video_thread = threading.Thread(target=self.update_video, daemon=True)
            self.video_thread.start()
            
        except Exception as e:
            self.video_label.config(text=f"Camera Error: {str(e)}")
            self.take_picture_button.config(state="disabled")
    
    def update_video(self):
        """Update the video display in a separate thread"""
        while self.camera_running and self.cap is not None:
            try:
                # Read frame from camera
                ret, frame = self.cap.read()
                
                if ret:
                    # Convert BGR to RGB
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    
                    # Resize frame to fit the display
                    frame_resized = cv2.resize(frame_rgb, (640, 480))
                    
                    # Convert to PIL Image
                    image = Image.fromarray(frame_resized)
                    photo = ImageTk.PhotoImage(image)
                    
                    # Update the label in the main thread
                    self.root.after(0, self.update_frame, photo)
                else:
                    break
                    
            except Exception as e:
                print(f"Error updating video: {e}")
                break
    
    def update_frame(self, photo):
        """Update the video frame in the main thread"""
        if not self.camera_running:
            return
        self.video_label.config(image=photo, text="")
        self.video_label.image = photo  # Keep a reference
    
    def takePicture(self) -> None:
        """Take a picture and save it"""
        if self.cap is not None and self.cap.isOpened():
            try:
                # Read current frame
                ret, frame = self.cap.read()
                
                if ret:
                    # Save image to file
                    cv2.imwrite(CAPTURED_IMAGE_FILENAME, frame)
                    
                    # Launch processing app and terminate this app
                    self.closeCameraApp()

            except Exception as e:
                print(f"Error taking picture: {e}")
    
    def closeCameraApp(self):
        """Close the camera app"""
        self.camera_running = False
        
        if self.cap is not None:
            self.cap.release()
        
        print("Sending model params:")
        print(f"Race: {self.race_var.get()}")
        print(f"Gender: {self.gender_var.get()}")
        
        self.root.destroy()
        launchProcessingApp(
            filename=CAPTURED_IMAGE_FILENAME,
            gender=self.gender_var.get(),
            race=self.race_var.get(),
            launch_camera_app=launchCameraApp
        )

def launchCameraApp() -> None:
    """Launch the camera application"""
    root = tk.Tk()
    app = CameraApp(root)
    
    try:
        root.mainloop()
    except KeyboardInterrupt:
        print("Application interrupted by user")
    except Exception as e:
        print(f"Application error: {e}")
    finally:
        # Ensure camera is released
        if hasattr(app, 'cap') and app.cap is not None:
            app.cap.release()
