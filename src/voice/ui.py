import tkinter as tk
from PIL import Image, ImageDraw
import pystray
import threading
import time

class InfernoUI:
    def __init__(self, on_quit_callback):
        self.on_quit_callback = on_quit_callback
        self.root = None
        self.tray = None
        self.popup = None

    def create_flame_icon(self):
        # Create a simple flame-like icon (orange triangle)
        width = 64
        height = 64
        image = Image.new('RGB', (width, height), (0, 0, 0))
        dc = ImageDraw.Draw(image)
        dc.polygon([(32, 5), (10, 55), (54, 55)], fill=(255, 69, 0)) # Orange flame
        return image

    def show_popup(self, text="Listening...", duration=2000):
        def _popup():
            popup = tk.Toplevel(self.root)
            popup.overrideredirect(True) # No borders
            popup.attributes("-topmost", True)
            popup.attributes("-alpha", 0.8)
            popup.configure(bg='black')
            
            # Position at bottom right
            screen_width = popup.winfo_screenwidth()
            screen_height = popup.winfo_screenheight()
            w, h = 200, 50
            popup.geometry(f"{w}x{h}+{screen_width-w-20}+{screen_height-h-60}")
            
            label = tk.Label(popup, text=text, fg="orange", bg="black", font=("Arial", 12, "bold"))
            label.pack(expand=True, fill="both")
            
            popup.after(duration, popup.destroy)

        if self.root:
            self.root.after(0, _popup)

    def setup_tray(self):
        menu = pystray.Menu(
            pystray.MenuItem("Inferno: Active", lambda: None, enabled=False),
            pystray.MenuItem("Quit", self.quit)
        )
        self.tray = pystray.Icon("Inferno", self.create_flame_icon(), "Inferno Assistant", menu)
        self.tray.run_detached()

    def quit(self, icon=None, item=None):
        if self.tray:
            self.tray.stop()
        if self.root:
            self.root.quit()
        if self.on_quit_callback:
            self.on_quit_callback()

    def run(self):
        self.root = tk.Tk()
        self.root.withdraw() # Hide main window
        self.setup_tray()
        self.root.mainloop()
