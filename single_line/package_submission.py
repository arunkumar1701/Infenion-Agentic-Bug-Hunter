"""
Submission Package Generator
Creates the final zip file for Infineon Hackathon submission.
"""

import os
import shutil
import zipfile
import sys
from pathlib import Path

def create_submission_structure(base_dir: str = "Submission_Files"):
    """Create the required folder structure."""
    if os.path.exists(base_dir):
        shutil.rmtree(base_dir)
    
    os.makedirs(base_dir)
    os.makedirs(os.path.join(base_dir, "code"))
    
    return base_dir

def copy_files(source_dir: str, target_dir: str):
    """Copy project files to submission folder."""
    
    # 1. Output CSV
    # User selected "output_multi_bug_lines_short.csv" as final
    possible_sources = [
        "output_multi_bug_lines_short.csv",
        "output_final.csv",
        "output.csv"
    ]
    
    output_source = None
    for src in possible_sources:
        if os.path.exists(src):
            output_source = src
            break
        
    if output_source:
        # Always name it output.csv in the submission
        shutil.copy2(output_source, os.path.join(target_dir, "output.csv"))
        print(f"✓ Copied {output_source} as output.csv")
    else:
        print("❌ Error: output.csv (or output_final.csv) not found!")
        sys.exit(1)
        
    # 2. Code Directory
    code_target = os.path.join(target_dir, "code")
    
    # Copy packages
    for pkg in ["agents", "pipeline", "utils"]:
        src = os.path.join(".", pkg)
        dst = os.path.join(code_target, pkg)
        if os.path.exists(src):
            shutil.copytree(src, dst)
            print(f"✓ Copied {pkg}/ package")
            
    # Copy main script
    shutil.copy2("main.py", code_target)
    print("✓ Copied main.py")
    
    # 3. Requirements
    # Logic to rename requirements-bug-hunter.txt to requirements.txt
    if os.path.exists("requirements-bug-hunter.txt"):
        shutil.copy2("requirements-bug-hunter.txt", os.path.join(target_dir, "requirements.txt"))
        print("✓ Copied and renamed requirements.txt")
    elif os.path.exists("requirements.txt"):
        shutil.copy2("requirements.txt", os.path.join(target_dir, "requirements.txt"))
        print("✓ Copied requirements.txt")
        
    # 4. README & Walkthrough
    if os.path.exists("README_BUG_HUNTER.md"):
        shutil.copy2("README_BUG_HUNTER.md", os.path.join(target_dir, "README.md"))
        print("✓ Copied and renamed README.md")

    if os.path.exists("PROJECT_WALKTHROUGH.md"):
        shutil.copy2("PROJECT_WALKTHROUGH.md", target_dir)
        print("✓ Copied PROJECT_WALKTHROUGH.md")
    
def create_zip(source_dir: str, zip_name: str):
    """Zip the submission folder."""
    print(f"\nCreating {zip_name}...")
    
    with zipfile.ZipFile(zip_name, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(source_dir):
            for file in files:
                file_path = os.path.join(root, file)
                # Calculate arcname to be relative to source_dir
                # We want the zip to contain the FOLDER 'Submission_Files' or similar?
                # The requirements usually say 'zip containing items', preventing a root bomb is good
                # But typically 'TeamName_Submission/output.csv' etc.
                
                rel_path = os.path.relpath(file_path, source_dir)
                # Put it inside a root folder matching the zip name (minus .zip)
                arcname = os.path.join(os.path.splitext(zip_name)[0], rel_path)
                zipf.write(file_path, arcname)
                
    print(f"✓ Created {zip_name} successfully")

def main():
    print("Preparing submission package...")
    
    # Team Name - can be customized
    team_name = "AgenticBugHunter"
    submission_dir = f"{team_name}_Submission"
    zip_name = f"{team_name}_Submission.zip"
    
    # 1. Create structure
    temp_dir = "temp_submission_build"
    create_submission_structure(temp_dir)
    
    # 2. Copy files
    copy_files(".", temp_dir)
    
    # 3. Zip it
    create_zip(temp_dir, zip_name)
    
    # Cleanup
    shutil.rmtree(temp_dir)
    print("\nDone!")

if __name__ == "__main__":
    main()
