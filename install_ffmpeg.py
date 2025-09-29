#!/usr/bin/env python3
"""
Project T - FFmpeg Auto-Installer
Automatically installs FFmpeg for highest quality downloads
"""

import os
import sys
import platform
import subprocess
import requests
import zipfile
import tempfile
import shutil

def print_banner():
    banner = """
╔═╗┌─┐┬ ┬┌─┐┬  ┌─┐┌┬┐  ╔══╗╔══╗
╠╣ │  ├─┤├┤ │  ├─┤ │   ║   ║   ║
╚  └─┘┴ ┴└─┘┴─┘┴ ┴ ┴   ╚══╝╚══╝
    FFmpeg Auto-Installer v1.0
    """
    print(banner)

def check_ffmpeg():
    """Check if FFmpeg is already installed"""
    try:
        subprocess.run(['ffmpeg', '-version'], 
                      capture_output=True, check=True)
        print("✅ FFmpeg is already installed")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False

def install_ffmpeg_windows():
    """Install FFmpeg on Windows"""
    try:
        print("🔧 Installing FFmpeg for Windows...")
        
        # Create temp directory
        temp_dir = tempfile.mkdtemp()
        ffmpeg_zip = os.path.join(temp_dir, "ffmpeg.zip")
        
        # Download FFmpeg
        print("📥 Downloading FFmpeg...")
        url = "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip"
        
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        with open(ffmpeg_zip, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        # Extract FFmpeg
        print("📦 Extracting FFmpeg...")
        with zipfile.ZipFile(ffmpeg_zip, 'r') as zip_ref:
            zip_ref.extractall(temp_dir)
        
        # Find ffmpeg.exe
        ffmpeg_dir = None
        for root, dirs, files in os.walk(temp_dir):
            if 'ffmpeg.exe' in files:
                ffmpeg_dir = root
                break
        
        if not ffmpeg_dir:
            print("❌ Could not find ffmpeg.exe")
            return False
        
        # Create Project T tools directory
        projectt_dir = os.path.join(os.path.expanduser("~"), "ProjectT", "Tools")
        if not os.path.exists(projectt_dir):
            os.makedirs(projectt_dir)
        
        # Copy FFmpeg binaries
        for exe in ['ffmpeg.exe', 'ffprobe.exe', 'ffplay.exe']:
            src = os.path.join(ffmpeg_dir, exe)
            if os.path.exists(src):
                shutil.copy2(src, projectt_dir)
                print(f"✅ Installed {exe}")
        
        # Add to PATH (current session)
        os.environ['PATH'] = projectt_dir + os.pathsep + os.environ['PATH']
        
        # Cleanup
        shutil.rmtree(temp_dir)
        
        print("🎉 FFmpeg installed successfully!")
        print(f"📍 Location: {projectt_dir}")
        
        return True
        
    except Exception as e:
        print(f"❌ Installation failed: {e}")
        return False

def install_ffmpeg_macos():
    """Install FFmpeg on macOS using Homebrew"""
    try:
        print("🔧 Installing FFmpeg for macOS...")
        subprocess.run(['brew', 'install', 'ffmpeg'], check=True)
        print("🎉 FFmpeg installed successfully!")
        return True
    except subprocess.CalledProcessError:
        print("❌ Homebrew not found. Please install FFmpeg manually:")
        print("   brew install ffmpeg")
        return False

def install_ffmpeg_linux():
    """Install FFmpeg on Linux"""
    try:
        print("🔧 Installing FFmpeg for Linux...")
        
        # Try apt (Ubuntu/Debian)
        try:
            subprocess.run(['sudo', 'apt', 'update'], check=True)
            subprocess.run(['sudo', 'apt', 'install', '-y', 'ffmpeg'], check=True)
            print("🎉 FFmpeg installed successfully!")
            return True
        except subprocess.CalledProcessError:
            pass
        
        # Try yum (CentOS/RHEL)
        try:
            subprocess.run(['sudo', 'yum', 'install', '-y', 'ffmpeg'], check=True)
            print("🎉 FFmpeg installed successfully!")
            return True
        except subprocess.CalledProcessError:
            pass
        
        print("❌ Could not install FFmpeg automatically.")
        print("💡 Please install manually:")
        print("   Ubuntu/Debian: sudo apt install ffmpeg")
        print("   CentOS/RHEL: sudo yum install ffmpeg")
        return False
        
    except Exception as e:
        print(f"❌ Installation failed: {e}")
        return False

def main():
    print_banner()
    
    if check_ffmpeg():
        return
    
    system = platform.system().lower()
    
    if system == 'windows':
        success = install_ffmpeg_windows()
    elif system == 'darwin':  # macOS
        success = install_ffmpeg_macos()
    elif system == 'linux':
        success = install_ffmpeg_linux()
    else:
        print(f"❌ Unsupported operating system: {system}")
        success = False
    
    if success:
        print("\n✨ FFmpeg installation complete!")
        print("🎯 You can now use MAXIMUM quality downloads in Project T YouTube Downloader")
    else:
        print("\n⚠️  FFmpeg installation failed.")
        print("💡 You can still use the downloader with single-format quality settings")

if __name__ == "__main__":
    main()