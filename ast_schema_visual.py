import ast

output = []
output.append("# Database Schema Visualization (Static Structure)")
output.append("\nBelow is the structure of all tables and columns defined in your code (parsed from `App.py`).\n")

# Read App.py
with open("App.py", "r", encoding="utf-8") as f:
    node = ast.parse(f.read())

for item in node.body:
    if isinstance(item, ast.ClassDef):
        # Check if inherits from db.Model
        base_names = [b.id for b in item.bases if isinstance(b, ast.Name)]
        base_attrs = [f"{b.value.id}.{b.attr}" for b in item.bases if isinstance(b, ast.Attribute)]
        
        if "db.Model" in base_attrs or "Model" in base_names:
            table_name = ""
            columns = []
            relations = []
            
            # Find __tablename__ and Column definitions
            for stmt in item.body:
                if isinstance(stmt, ast.Assign):
                    # Check __tablename__
                    if isinstance(stmt.targets[0], ast.Name) and stmt.targets[0].id == "__tablename__":
                        table_name = stmt.value.value if hasattr(stmt.value, "value") else str(stmt.value)
                    
                    # Check Column or Relationship
                    if hasattr(stmt.value, "func") and hasattr(stmt.value.func, "value") and stmt.value.func.value.id == "db":
                        target = stmt.targets[0].id
                        func_name = stmt.value.func.attr
                        
                        if func_name == "Column":
                            # Extract arguments
                            col_type = stmt.value.args[0].attr if hasattr(stmt.value.args[0], "attr") else str(stmt.value.args[0])
                            is_pk = False
                            is_nullable = True
                            
                            for k in stmt.value.keywords:
                                if k.arg == "primary_key": is_pk = getattr(k.value, "value", str(k.value))
                                if k.arg == "nullable": is_nullable = getattr(k.value, "value", str(k.value))
                            
                            # Check Fk
                            fk_str = ""
                            for arg in stmt.value.args:
                                if hasattr(arg, "func") and hasattr(arg.func, "attr") and arg.func.attr == "ForeignKey":
                                    fk_str = arg.args[0].value if hasattr(arg.args[0], "value") else str(arg.args[0])
                            
                            columns.append((target, col_type, is_pk, is_nullable, fk_str))
                        
                        elif func_name == "relationship":
                            related_to = stmt.value.args[0].value if hasattr(stmt.value.args[0], "value") else str(stmt.value.args[0])
                            relations.append((target, related_to))

            output.append(f"## {item.name} (`{table_name or item.name.lower()}`)")
            if columns:
                output.append("| Column Name | Type | Primary Key | Nullable | Foreign Key |")
                output.append("| --- | --- | --- | --- | --- |")
                for c in columns:
                    output.append(f"| {c[0]} | {c[1]} | {c[2]} | {c[3]} | {c[4]} |")
            
            if relations:
                output.append("\n**Relationships:**")
                for r in relations:
                    output.append(f"- `{r[0]}` -> `{r[1]}`")
            output.append("\n")

output.append("\n### 💡 Running the Site")
output.append("These tables are the structure designed to hold data in MySQL once connected.")
output.append("The 'Could not connect' error you see in login is because the MySQL server is not currently reachable with current placeholder credentials.")

with open("schema_output.md", "w", encoding="utf-8") as f:
    f.write("\n".join(output))
print("✅ Saved to schema_output.md")
