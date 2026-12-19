def read_file(path):
    try:
        with open(path) as f:
            return f.read()
    except FileNotFoundError:
        return f"no file with name '{path}' exists"
    
TOOLS = {"read_file": read_file}
