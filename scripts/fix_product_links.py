import os, re

directory = "templates"
pattern = r'product\.html\?'
replacement = '/product?'

files_modified = []

for filename in os.listdir(directory):
    if filename.endswith(".html"):
        path = os.path.join(directory, filename)
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check if replacement is needed
        if re.search(pattern, content):
            new_content = re.sub(pattern, replacement, content)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            files_modified.append(filename)

print(f"Modified product links in: {', '.join(files_modified) if files_modified else 'None'}")
