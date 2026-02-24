#!/usr/bin/env python3
"""
Finova Dependency Installer
One-click installation of all Python dependencies
"""
import subprocess
import sys
import os
from pathlib import Path

def install_requirements():
    """Install all requirements from requirements.txt"""
    
    print("=" * 70)
    print("🔧 FINOVA DEPENDENCY INSTALLER")
    print("=" * 70)
    
    # Check if we're in a virtual environment
    in_venv = sys.prefix != sys.base_prefix
    
    if not in_venv:
        print("\n⚠️  WARNING: Not in a virtual environment!")
        print("It's recommended to use a virtual environment.")
        print("\nCreate one with:")
        print("  python -m venv venv")
        print("  venv\\Scripts\\activate  (Windows)")
        print("  source venv/bin/activate  (Linux/Mac)")
        
        response = input("\nContinue anyway? (y/n): ")
        if response.lower() != 'y':
            print("Exiting...")
            return 1
    
    # Find requirements.txt
    req_file = Path(__file__).parent / "requirements.txt"
    
    if not req_file.exists():
        print(f"\nrequirements.txt not found at: {req_file}")
        return 1
    
    print(f"\nInstalling dependencies from: {req_file}")
    print("\nThis may take a few minutes...\n")
    
    try:
        # Upgrade pip first
        print("Upgrading pip...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "pip"])
        
        # Install requirements
        print("\nInstalling packages...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", str(req_file)])
        
        print("\n" + "=" * 70)
        print("INSTALLATION COMPLETE!")
        print("=" * 70)
        print("\nInstalled packages summary:")
        
        # Show key packages
        key_packages = [
            "fastapi", "uvicorn", "sqlalchemy", "pandas", 
            "numpy", "scikit-learn", "xgboost"
        ]
        
        for package in key_packages:
            try:
                result = subprocess.run(
                    [sys.executable, "-m", "pip", "show", package],
                    capture_output=True, text=True
                )
                if result.returncode == 0:
                    for line in result.stdout.split('\n'):
                        if line.startswith('Version:'):
                            print(f"   {package:20} {line.split(':')[1].strip()}")
                            break
            except:
                pass
        
        print("\n Next steps:")
        print("  1. cd src/backend")
        print("  2. python init_database.py")
        print("  3. python startup.py")
        
        return 0
        
    except subprocess.CalledProcessError as e:
        print(f"\n Installation failed: {e}")
        return 1
    except Exception as e:
        print(f"\n Unexpected error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(install_requirements())
