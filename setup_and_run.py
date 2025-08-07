"""
Setup and Run Script for AI-Powered Complaint Management System
"""

import subprocess
import sys
import os

def install_requirements():
    """Install all required packages"""
    print("🚀 Setting up AI-Powered Complaint Management System...")
    print("=" * 60)
    
    # Required packages
    packages = [
        "streamlit==1.28.0",
        "pandas==2.0.3",
        "plotly==5.15.0",
        "numpy==1.24.3"
    ]
    
    # Advanced AI packages (optional but recommended)
    ai_packages = [
        "nltk==3.8.1",
        "textblob==0.17.1",
        "scikit-learn==1.3.0",
        "spacy==3.7.2"
    ]
    
    print("📦 Installing core packages...")
    for package in packages:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package], 
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print(f"✅ {package}")
        except subprocess.CalledProcessError:
            print(f"❌ Failed to install {package}")
    
    print("\n🤖 Installing AI/ML packages...")
    for package in ai_packages:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package],
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print(f"✅ {package}")
        except subprocess.CalledProcessError:
            print(f"⚠️ {package} (optional - system will work without it)")
    
    print("\n🎉 Installation complete!")
    print("\n" + "=" * 60)
    print("🚀 Starting the application...")
    print("📱 The app will open in your browser automatically")
    print("🔐 Login with any username/password or use Demo Mode")
    print("=" * 60)

def run_application():
    """Run the Streamlit application"""
    try:
        subprocess.run([sys.executable, "-m", "streamlit", "run", "main.py"])
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user")
    except Exception as e:
        print(f"❌ Error running application: {e}")

if __name__ == "__main__":
    install_requirements()
    run_application()
