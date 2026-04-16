import difflib

class AppManager:
    def __init__(self, index=None):
        self.index = index if index else {}

    def resolve(self, app_name):
        app_name = app_name.lower()
        if app_name in self.index:
            return self.index[app_name]
        
        # Fuzzy match
        matches = difflib.get_close_matches(app_name, self.index.keys(), n=1, cutoff=0.5)
        if matches:
            return self.index[matches[0]]
        
        # Substring match fallback
        for name in self.index:
            if app_name in name:
                return self.index[name]
                
        return None
