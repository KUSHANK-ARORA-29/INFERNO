import os
import subprocess

class AppLauncher:
    @staticmethod
    def launch(path):
        if not os.path.exists(path):
            return False
        try:
            # os.startfile is non-blocking on Windows
            os.startfile(path)
            return True
        except Exception as e:
            print(f"Launch error: {e}")
            return False
