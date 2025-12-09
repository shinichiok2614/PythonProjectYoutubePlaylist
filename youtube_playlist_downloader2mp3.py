import os
import yt_dlp

ROOT_DIR = "download"
os.makedirs(ROOT_DIR, exist_ok=True)


# ========== TẠO LABEL CHẤT LƯỢNG ==========

def human_label_from_format(f):
    height = f.get("height") or "?"
    fps = f.get("fps") or "?"
    ext = f.get("ext") or "?"
    size = f.get("filesize") or f.get("filesize_approx") or 0
    size_text = f"{size / (1024 * 1024):.1f} MB" if size else "?"
    return f"{height}p - {fps}fps - {ext} - {size_text}"


# ========== LẤY FORMAT MP4 ==========
def list_formats(sample_video_url):
    print("🔍 Đang lấy danh sách chất lượng từ video mẫu...\n")
    ydl_opts = {"quiet": True, "skip_download": True}
    formats = []

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(sample_video_url, download=False)

        for f in info.get("formats", []):
            has_video = f.get("vcodec") != "none"
            has_audio = f.get("acodec") != "none"

            if has_video and has_audio:
                fmt = {
                    "format_id": f["format_id"],
                    "height": f.get("height") or 0,
                    "ext": f.get("ext"),
                    "fps": f.get("fps"),
                    "filesize": f.get("filesize") or f.get("filesize_approx"),
                }
                fmt["label"] = human_label_from_format(f)
                formats.append(fmt)

    unique = {}
    for f in formats:
        key = (f["height"], f["ext"])
        if key not in unique or (f["filesize"] or 0) > (unique[key].get("filesize") or 0):
            unique[key] = f

    result = sorted(unique.values(), key=lambda x: x["height"], reverse=True)
    return [{"format_id": r["format_id"], "label": r["label"]} for r in result]


# ========== TẢI MP4 ==========

def download_playlist_mp4(url, format_id):
    print("🔍 Đang phân tích playlist...\n")

    with yt_dlp.YoutubeDL({"quiet": True}) as ydl:
        info = ydl.extract_info(url, download=False)

    playlist_title = info.get("title", "Playlist")
    safe_title = "".join(c for c in playlist_title if c not in r'\/:*?"<>|')
    playlist_folder = os.path.join(ROOT_DIR, safe_title)
    os.makedirs(playlist_folder, exist_ok=True)

    print(f"📁 Playlist: {playlist_title}")
    print("📂 Thư mục lưu:", playlist_folder, "\n")

    ydl_opts = {
        "format": format_id,
        "merge_output_format": "mp4",
        "outtmpl": os.path.join(playlist_folder, "%(playlist_index)03d - %(title)s.%(ext)s"),
        "fragment_threads": 10,
        "concurrent_fragment_downloads": 10,
        "http_chunk_size": 10485760,
        "quiet": False,
    }

    print("⬇️ Đang tải playlist MP4...\n")

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

    print("\n🎉 Hoàn tất! MP4 lưu tại:", playlist_folder)


# ========== TẢI MP3 ==========

def download_playlist_mp3(url):
    print("🔍 Đang phân tích playlist...\n")

    with yt_dlp.YoutubeDL({"quiet": True}) as ydl:
        info = ydl.extract_info(url, download=False)

    playlist_title = info.get("title", "Playlist")
    safe_title = "".join(c for c in playlist_title if c not in r'\/:*?"<>|')
    playlist_folder = os.path.join(ROOT_DIR, safe_title + "_MP3")
    os.makedirs(playlist_folder, exist_ok=True)

    print(f"🎵 Playlist: {playlist_title}")
    print("📂 Lưu MP3 tại:", playlist_folder, "\n")

    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": os.path.join(playlist_folder, "%(playlist_index)03d - %(title)s.%(ext)s"),
        "quiet": False,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }
        ],
    }

    print("⬇️ Đang tải playlist MP3...\n")

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

    print("\n🎉 Hoàn tất! MP3 lưu tại:", playlist_folder)


# ========== MAIN APP ==========

if __name__ == "__main__":
    playlist_url = input("Nhập link playlist YouTube: ").strip()

    print("""
Chọn chế độ tải:
1) Tải Video MP4 (có chọn chất lượng)
2) Tải MP3 (audio-only)
""")

    mode = input("Chọn (1/2): ").strip()

    # --- MODE 2: MP3 ---
    if mode == "2":
        download_playlist_mp3(playlist_url)
        exit()

    # --- MODE 1: MP4 ---
    with yt_dlp.YoutubeDL({"quiet": True}) as ydl:
        pl_info = ydl.extract_info(playlist_url, download=False)

    first_video = next((e for e in pl_info.get("entries") if e), None)
    video_url = first_video.get("webpage_url")

    formats = list_formats(video_url)

    print("\n🎬 Danh sách chất lượng:")
    for i, f in enumerate(formats):
        print(f"{i+1}. {f['label']}")

    choice = int(input("\nChọn chất lượng (1..n): ")) - 1
    format_id = formats[choice]["format_id"]

    download_playlist_mp4(playlist_url, format_id)
