tools_desc = [{
    "type": "function",
    "function": {
        "name": "read_file",
        "description": "Read and return the contents of a text file.",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Path to the file"}
            },
            "required": ["path"],
        },
    },
}]

def make_tools(sb):
    def read_file(path):
        code, out = sb.run(["cat", "--", path])
        return out if code == 0 else f"Error: {out}"

    def list_files():
        code, out = sb.run(["ls", "-la"])
        return out

    return {
        "read_file": read_file,
        "list_files": list_files,
    }
