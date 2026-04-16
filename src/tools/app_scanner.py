import os
import json

class AppScanner:
    def __init__(self, cache_file="app_index.json"):
        self.cache_file = cache_file
        self.index = self._load_cache()

    def _load_cache(self):
        if os.path.exists(self.cache_file):
            with open(self.cache_file, 'r') as f:
                return json.load(f)
        return {}

    def save_cache(self):
        with open(self.cache_file, 'w') as f:
            json.dump(self.index, f, indent=4)

    def scan(self, paths=None):
        if paths is None:
            paths = [
                os.environ.get("ProgramFiles", "C:\\Program Files"),
                os.environ.get("ProgramFiles(x86)", "C:\\Program Files (x86)"),
                os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs")
            ]
        
        for path in paths:
            if not os.path.exists(path): continue
            for root, dirs, files in os.walk(path):
                # Shallow scan: only look 2 levels deep for performance
                if root.count(os.sep) - path.count(os.sep) > 2:
                    del dirs[:]
                    continue
                
                for file in files:
                    if file.endswith(".exe"):
                        name = os.path.splitext(file)[0].lower()
                        self.index[name] = os.path.join(root, file)
        self.save_cache()
