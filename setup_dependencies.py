import os
import subprocess
import sys

print("🔧 आवश्यक Python modules तपासत आहोत...\n")

# लागणारे modules
modules = [
    "pandas",
    "requests",
    "lxml",
    "openpyxl"
]

def install_module(package):
    """Install missing Python packages automatically"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        print(f"✅ {package} यशस्वीरित्या install झाला!")
    except Exception as e:
        print(f"❌ {package} install करताना त्रुटी आली: {e}")

# प्रत्येक module install करा
for module in modules:
    try:
        __import__(module)
        print(f"☑️ {module} आधीपासूनच install आहे.")
    except ImportError:
        print(f"📦 {module} install करत आहोत...")
        install_module(module)

print("\n🎉 सर्व dependencies तयार! आता तुम्ही बॉट चालवू शकता:")
print("👉 python Parived_Fundamental_Scoring_Bot_Full_v3.1_CompleteMetrics.py")
