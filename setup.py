"""
Setup script for AI Complaint Management System with MySQL
"""
import subprocess
import sys
import os

def install_packages():
    """Install required packages"""
    print("🚀 Setting up AI Complaint Management System with MySQL...")
    print("=" * 50)
    
    packages = [
        "streamlit",
        "pandas", 
        "plotly",
        "numpy",
        "nltk",
        "scikit-learn",
        "mysql-connector-python"
    ]
    
    for package in packages:
        try:
            print(f"Installing {package}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f"✅ {package} installed successfully")
        except subprocess.CalledProcessError:
            print(f"⚠️ Failed to install {package}")
    
    print("\n🎉 Setup complete!")
    print("\n📋 Next steps:")
    print("1. Install MySQL server on your system")
    print("2. Create a database named 'complaint_system'")
    print("3. Update the MySQL credentials in main.py")
    print("4. Run: streamlit run main.py")

if __name__ == "__main__":
    install_packages()
