"""
Run the AI Complaint Management System
"""
import subprocess
import sys

def run_app():
    """Run the Streamlit application"""
    print("🚀 Starting AI Complaint Management System...")
    print("📱 Opening in your browser...")
    print("🔐 Use Demo Mode or create an account to get started")
    print("=" * 50)
    
    try:
        subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"])
    except KeyboardInterrupt:
        print("\n👋 Application stopped")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    run_app()
