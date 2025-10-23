#!/usr/bin/env python3
import py_compile
import sys
import os

def check_python_files(directory):
    errors = []
    checked = 0
    
    for root, dirs, files in os.walk(directory):
        if '__pycache__' in root or '.git' in root:
            continue
            
        for file in files:
            if file.endswith('.py'):
                filepath = os.path.join(root, file)
                try:
                    py_compile.compile(filepath, doraise=True)
                    checked += 1
                    print(f"✓ {filepath}")
                except py_compile.PyCompileError as e:
                    errors.append((filepath, str(e)))
                    print(f"✗ {filepath}")
    
    print(f"\n{'='*60}")
    print(f"Checked {checked} Python files")
    
    if errors:
        print(f"\n{len(errors)} files with syntax errors:")
        for filepath, error in errors:
            print(f"\n{filepath}:")
            print(f"  {error}")
        return False
    else:
        print("\n✓ All Python files have valid syntax!")
        return True

if __name__ == "__main__":
    directories = ['src', 'tests', 'examples']
    
    print("Checking Python syntax...\n")
    
    all_ok = True
    for directory in directories:
        if os.path.exists(directory):
            print(f"\nChecking {directory}/")
            print("-" * 60)
            if not check_python_files(directory):
                all_ok = False
    
    if not all_ok:
        sys.exit(1)
    else:
        print("\n✓ All syntax checks passed!")
        sys.exit(0)
