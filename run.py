"""
Interactive Terminal Menu & Launcher
Geo-Fenced Tourist Risk Segmentation (INT 396)
"""

import os
import sys
import webbrowser
import subprocess

def get_python_cmd():
    # If python 3.12 is in AppData on Windows, prefer it
    local_app_data = os.environ.get("LOCALAPPDATA", "")
    py312 = os.path.join(local_app_data, "Programs", "Python", "Python312", "python.exe")
    if os.path.exists(py312):
        return py312
    return sys.executable

def main():
    py = get_python_cmd()
    
    while True:
        print("\n" + "=" * 65)
        print("  GEO-FENCED TOURIST RISK SEGMENTATION (INT 396)")
        print("  Unsupervised Machine Learning - K-Means Clustering")
        print("=" * 65)
        print(" [1] Run End-to-End Pipeline (Compile Features, Train, Validate)")
        print(" [2] Launch Interactive Web Dashboard (Flask + Leaflet + Chart.js)")
        print(" [3] Run Verification & Unit Test Suite")
        print(" [4] Run SOTA Algorithmic Benchmark (K-Means++ vs GMM vs DBSCAN vs Ward)")
        print(" [5] Open Generated Reports & Datasets Directory")
        print(" [6] Exit")
        print("=" * 65)
        
        choice = input("Enter choice [1-6]: ").strip()
        
        if choice == "1":
            print("\nExecuting run_pipeline.py...")
            subprocess.run([py, "run_pipeline.py"])
        elif choice == "2":
            print("\nStarting Web Application...")
            print("Access via web browser at: http://127.0.0.1:5000")
            try:
                webbrowser.open("http://127.0.0.1:5000")
            except Exception:
                pass
            subprocess.run([py, "app.py"])
        elif choice == "3":
            print("\nExecuting test_pipeline.py...")
            subprocess.run([py, "test_pipeline.py"])
        elif choice == "4":
            print("\nExecuting benchmark_sota.py...")
            subprocess.run([py, "benchmark_sota.py"])
        elif choice == "5":
            data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reports")
            print(f"\nOpening reports directory: {data_dir}")
            if sys.platform == "win32":
                os.startfile(data_dir)
            else:
                print(f"Reports are located at: {data_dir}")
        elif choice == "6":
            print("Exiting. Good luck with your INT 396 submission!")
            break
        else:
            print("Invalid selection. Please choose between 1 and 5.")

if __name__ == "__main__":
    main()
