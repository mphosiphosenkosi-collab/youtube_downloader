import tkinter as tk
from tkinter import ttk, filedialog, scrolledtext
import threading
import os
import sys
import subprocess
import importlib
import requests
import zipfile
import tempfile
import shutil

# =============================================
# AUTO-INSTALL DEPENDENCIES INCLUDING FFMPEG
# =============================================
def install_dependencies():
    """Automatically install missing dependencies and FFmpeg"""
    required_packages = ['yt-dlp']
    
    for package in required_packages:
        try:
            importlib.import_module(package.replace('-', '_'))
            print(f"✅ {package} is already installed")
        except ImportError:
            print(f"📦 Installing {package}...")
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install", package])
                print(f"✅ {package} installed successfully")
            except subprocess.CalledProcessError:
                print(f"❌ Failed to install {package}")
                return False
    
    # Check if FFmpeg is available
    if not check_ffmpeg():
        print("🔧 FFmpeg not found. Installing...")
        if not install_ffmpeg_windows():
            print("❌ Failed to install FFmpeg")
            return False
    
    return True

def check_ffmpeg():
    """Check if FFmpeg is available in PATH"""
    try:
        subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False

def install_ffmpeg_windows():
    """Download and install FFmpeg for Windows"""
    try:
        # Create temp directory
        temp_dir = tempfile.mkdtemp()
        ffmpeg_zip = os.path.join(temp_dir, "ffmpeg.zip")
        
        # Download FFmpeg (using a direct download link)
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
        for root, dirs, files in os.walk(temp_dir):
            if 'ffmpeg.exe' in files:
                ffmpeg_dir = root
                break
        else:
            print("❌ Could not find ffmpeg.exe in downloaded files")
            return False
        
        # Copy to Python Scripts directory or current directory
        scripts_dir = os.path.dirname(sys.executable)
        dest_dir = os.path.join(scripts_dir, "ffmpeg")
        
        if not os.path.exists(dest_dir):
            os.makedirs(dest_dir)
        
        # Copy FFmpeg binaries
        for exe in ['ffmpeg.exe', 'ffprobe.exe', 'ffplay.exe']:
            src = os.path.join(ffmpeg_dir, exe)
            if os.path.exists(src):
                shutil.copy2(src, dest_dir)
                print(f"✅ Copied {exe}")
        
        # Add to PATH for current session
        os.environ['PATH'] = dest_dir + os.pathsep + os.environ['PATH']
        
        # Cleanup
        shutil.rmtree(temp_dir)
        
        print("✅ FFmpeg installed successfully")
        return True
        
    except Exception as e:
        print(f"❌ Error installing FFmpeg: {e}")
        return False

# Install dependencies before importing
if install_dependencies():
    import yt_dlp
else:
    print("❌ Please install dependencies manually")
    sys.exit(1)

# =============================================
# MAIN APPLICATION
# =============================================
class YouTubeDownloaderGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("YouTube Downloader 2025 - powered by Project-T")
        self.root.geometry("700x600")
        
        self.setup_ui()
    
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_label = tk.Label(main_frame, text="🎬 YouTube Downloader 2024", 
                              font=('Arial', 16, 'bold'), fg='#0066cc')
        title_label.pack(pady=(0, 15))
        
        # URL input
        url_frame = tk.Frame(main_frame)
        url_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(url_frame, text="YouTube URL:", font=('Arial', 10, 'bold')).pack(anchor=tk.W)
        self.url_entry = tk.Entry(url_frame, font=('Arial', 11), width=60)
        self.url_entry.pack(fill=tk.X, pady=(5, 0))
        self.url_entry.insert(0, "https://www.youtube.com/watch?v=dQw4w9WgXcQ")
        
        # Download options
        options_frame = tk.LabelFrame(main_frame, text="Download Options", font=('Arial', 10, 'bold'), pady=10)
        options_frame.pack(fill=tk.X, pady=10)
        
        # Format selection
        tk.Label(options_frame, text="Download as:").pack(anchor=tk.W, padx=10)
        format_frame = tk.Frame(options_frame)
        format_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.format_var = tk.StringVar(value="video")
        tk.Radiobutton(format_frame, text="🎥 Video (MP4)", variable=self.format_var, value="video").pack(side=tk.LEFT)
        tk.Radiobutton(format_frame, text="🎵 Audio (MP3)", variable=self.format_var, value="audio").pack(side=tk.LEFT, padx=(20,0))
        
        # Quality selection (simplified to avoid format merging issues)
        quality_frame = tk.Frame(options_frame)
        quality_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(quality_frame, text="Quality:").pack(side=tk.LEFT)
        self.quality_var = tk.StringVar(value="single")
        tk.Radiobutton(quality_frame, text="Single Format (No FFmpeg needed)", 
                      variable=self.quality_var, value="single").pack(side=tk.LEFT, padx=(10,0))
        tk.Radiobutton(quality_frame, text="Best Quality (Requires FFmpeg)", 
                      variable=self.quality_var, value="best").pack(side=tk.LEFT, padx=(10,0))
        
        # Output directory
        path_frame = tk.Frame(main_frame)
        path_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(path_frame, text="Download Folder:", font=('Arial', 10, 'bold')).pack(anchor=tk.W)
        path_input_frame = tk.Frame(path_frame)
        path_input_frame.pack(fill=tk.X, pady=(5,0))
        
        self.path_var = tk.StringVar(value=os.path.join(os.path.expanduser("~"), "Downloads"))
        tk.Entry(path_input_frame, textvariable=self.path_var, font=('Arial', 10)).pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Button(path_input_frame, text="📁 Browse", command=self.browse_folder).pack(side=tk.RIGHT, padx=(5,0))
        
        # Control buttons
        btn_frame = tk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=15)
        
        tk.Button(btn_frame, text="🚀 Download Video", command=self.start_download,
                 bg='#28a745', fg='white', font=('Arial', 11, 'bold'), padx=20, pady=8).pack(side=tk.LEFT)
        tk.Button(btn_frame, text="🔍 Get Video Info", command=self.get_video_info,
                 bg='#17a2b8', fg='white', font=('Arial', 10), padx=15, pady=6).pack(side=tk.LEFT, padx=(10,0))
        
        # Progress bar
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.pack(fill=tk.X, pady=5)
        
        self.status_label = tk.Label(main_frame, text="Ready to download...", font=('Arial', 9), fg='#666')
        self.status_label.pack()
        
        # Log area
        log_frame = tk.LabelFrame(main_frame, text="Download Log", font=('Arial', 10, 'bold'))
        log_frame.pack(fill=tk.BOTH, expand=True, pady=(10,0))
        
        self.log_text = scrolledtext.ScrolledText(log_frame, font=('Consolas', 9), wrap=tk.WORD)
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.log_message("✅ YouTube Downloader ready!")
        self.log_message("💡 FFmpeg status: " + ("Installed" if check_ffmpeg() else "Not found - using single format downloads"))
    
    def browse_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.path_var.set(folder)
    
    def log_message(self, message):
        self.log_text.insert(tk.END, f"{message}\n")
        self.log_text.see(tk.END)
        self.root.update()
    
    def update_status(self, message):
        self.status_label.config(text=message)
        self.root.update()
    
    def get_video_info(self):
        url = self.url_entry.get().strip()
        if not url:
            self.log_message("❌ Please enter a YouTube URL")
            return
        
        try:
            self.log_message("\n🔍 Fetching video information...")
            
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                self.log_message(f"📹 Title: {info.get('title', 'Unknown')}")
                self.log_message(f"⏱️ Duration: {info.get('duration', 'Unknown')} seconds")
                self.log_message(f"👤 Channel: {info.get('uploader', 'Unknown')}")
                self.log_message(f"📊 Views: {info.get('view_count', 'Unknown')}")
                self.log_message("✅ Video information retrieved successfully!")
                
        except Exception as e:
            self.log_message(f"❌ Error getting video info: {str(e)}")
    
    def start_download(self):
        url = self.url_entry.get().strip()
        if not url:
            self.log_message("❌ Please enter a YouTube URL")
            return
        
        # Create download folder if it doesn't exist
        download_path = self.path_var.get()
        if not os.path.exists(download_path):
            os.makedirs(download_path)
        
        # Start download in thread
        self.progress.start()
        self.update_status("Downloading...")
        thread = threading.Thread(target=self.download_video, daemon=True)
        thread.start()
    
    def download_video(self):
        url = self.url_entry.get().strip()
        download_path = self.path_var.get()
        format_type = self.format_var.get()
        quality_mode = self.quality_var.get()
        
        try:
            self.log_message(f"\n🚀 Starting download...")
            
            # Configure yt-dlp options
            ydl_opts = {
                'outtmpl': os.path.join(download_path, '%(title)s.%(ext)s'),
                'progress_hooks': [self.progress_hook],
            }
            
            if format_type == "audio":
                # Download as MP3
                ydl_opts.update({
                    'format': 'bestaudio/best',
                    'postprocessors': [{
                        'key': 'FFmpegExtractAudio',
                        'preferredcodec': 'mp3',
                        'preferredquality': '192',
                    }],
                })
                self.log_message("🎵 Downloading as MP3 audio...")
            else:
                # Download as video
                if quality_mode == "single" or not check_ffmpeg():
                    # Use single format that doesn't require merging
                    ydl_opts['format'] = 'best[ext=mp4]/best'
                    self.log_message("🎥 Downloading as single-format MP4 (no FFmpeg needed)...")
                else:
                    # Use best quality with merging (requires FFmpeg)
                    ydl_opts['format'] = 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best'
                    self.log_message("🎥 Downloading best quality MP4 (using FFmpeg)...")
            
            # Perform download
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                video_title = info.get('title', 'Unknown')
                
            self.log_message(f"✅ Download completed: {video_title}")
            self.update_status("Download completed!")
            
        except Exception as e:
            error_msg = str(e)
            self.log_message(f"❌ Download error: {error_msg}")
            
            # Provide helpful suggestions
            if "ffmpeg" in error_msg.lower():
                self.log_message("💡 Solution: Install FFmpeg or use 'Single Format' quality option")
            elif "private" in error_msg.lower():
                self.log_message("💡 This video is private or unavailable")
            else:
                self.log_message("💡 Try a different video or check your internet connection")
                
            self.update_status("Download failed!")
        finally:
            self.progress.stop()
    
    def progress_hook(self, d):
        """Progress callback for yt-dlp"""
        if d['status'] == 'downloading':
            percent = d.get('_percent_str', '0%').strip()
            speed = d.get('_speed_str', 'N/A').strip()
            eta = d.get('_eta_str', 'N/A').strip()
            
            self.update_status(f"Downloading: {percent} | Speed: {speed} | ETA: {eta}")
            
        elif d['status'] == 'finished':
            filename = d.get('filename', 'Unknown')
            self.log_message(f"📁 File saved: {os.path.basename(filename)}")

# =============================================
# RUN APPLICATION
# =============================================
if __name__ == "__main__":
    root = tk.Tk()
    app = YouTubeDownloaderGUI(root)
    root.mainloop()