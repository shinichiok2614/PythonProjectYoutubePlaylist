import os
import yt_dlp

ROOT_DIR = "download"
os.makedirs(ROOT_DIR, exist_ok=True)


def human_label_from_format(f):
    """Tạo nhãn thân thiện từ dict format"""
    height = f.get("height") or "?"
    fps = f.get("fps") or "?"
    ext = f.get("ext") or "?"
    size = f.get("filesize") or f.get("filesize_approx") or 0
    if size:
        size_mb = size / (1024 * 1024)
        size_text = f"{size_mb:.1f} MB"
    else:
        size_text = "?"
    return f"{height}p - {fps}fps - {ext} - {size_text}"


def list_formats(sample_video_url):
    """
    Trả về list các format progressive (có cả audio & video) theo thứ tự
    từ cao xuống thấp; mỗi phần tử là dict với keys: format_id, label
    """
    print("🔍 Đang lấy danh sách chất lượng từ video mẫu...\n")
    ydl_opts = {"quiet": True, "skip_download": True}
    formats = []

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(sample_video_url, download=False)

        for f in info.get("formats", []):
            # Chỉ quan tâm: có video + audio (progressive) hoặc đơn file mp4
            has_video = f.get("vcodec") and f.get("vcodec") != "none"
            has_audio = f.get("acodec") and f.get("acodec") != "none"
            # ưu tiên những format vừa có video vừa có audio
            if has_video and has_audio:
                fmt = {
                    "format_id": f.get("format_id"),
                    "height": f.get("height") or 0,
                    "fps": f.get("fps") or 0,
                    "ext": f.get("ext") or "unknown",
                    "filesize": f.get("filesize") or f.get("filesize_approx") or 0
                }
                fmt["label"] = human_label_from_format(f)
                formats.append(fmt)

    # loại trùng theo (height, ext) hoặc format_id, giữ bản cao nhất
    # sắp giảm dần theo height, nếu height bằng nhau thì theo filesize
    unique_by_height_ext = {}
    for f in formats:
        key = (f["height"], f["ext"])
        prev = unique_by_height_ext.get(key)
        if not prev or (f["filesize"] and f["filesize"] > prev.get("filesize", 0)):
            unique_by_height_ext[key] = f

    result = sorted(unique_by_height_ext.values(), key=lambda x: (x["height"] or 0, x["filesize"] or 0), reverse=True)
    # đảm bảo có format_id và label
    return [{"format_id": r["format_id"], "label": r["label"]} for r in result]


def download_playlist(url, format_id):
    print("🔍 Đang phân tích playlist...\n")

    # Lấy thông tin playlist (để lấy title + index)
    with yt_dlp.YoutubeDL({"quiet": True}) as ydl:
        info = ydl.extract_info(url, download=False)

    playlist_title = info.get("title", "Playlist")
    # Loại bỏ ký tự không hợp lệ của folder name trên Windows
    safe_title = "".join(c for c in playlist_title if c not in r'\/:*?"<>|').strip() or "Playlist"
    playlist_folder = os.path.join(ROOT_DIR, safe_title)
    os.makedirs(playlist_folder, exist_ok=True)

    print(f"📁 Playlist: {playlist_title}")
    print(f"📂 Lưu vào thư mục: {playlist_folder}\n")

    ydl_opts = {
        "outtmpl": os.path.join(playlist_folder, "%(playlist_index)03d - %(title)s.%(ext)s"),
        "format": format_id,
        "merge_output_format": "mp4",
        # Tăng tốc (Cách 1)
        "fragment_threads": 10,
        "concurrent_fragment_downloads": 10,
        "http_chunk_size": 10485760,
        "retries": 20,
        "file_access_retries": 20,
        "quiet": False,
    }

    print("⬇️ Đang tải playlist...\n")
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        print("\n🎉 Tải hoàn tất!")
        print("📁 Lưu tại:", playlist_folder)

    except Exception as e:
        print("❌ Lỗi khi tải playlist:", e)


if __name__ == "__main__":
    playlist_url = input("Nhập link playlist YouTube: ").strip()
    if not playlist_url:
        print("URL trống, thoát.")
        exit(1)

    # Lấy video đầu tiên trong playlist an toàn hơn qua webpage_url
    try:
        with yt_dlp.YoutubeDL({"quiet": True}) as ydl:
            pl_info = ydl.extract_info(playlist_url, download=False)
            # pl_info["entries"] có thể chứa dicts; tìm entry đầu không None
            first_entry = None
            for e in pl_info.get("entries", []):
                if e:
                    first_entry = e
                    break
            if not first_entry:
                print("Không tìm thấy video trong playlist.")
                exit(1)
            # ưu tiên webpage_url, nếu không có dùng id hoặc url
            first_video_url = first_entry.get("webpage_url") or first_entry.get("url") or first_entry.get("id")
    except Exception as e:
        print("❌ Lỗi khi lấy info playlist:", e)
        exit(1)

    # Lấy danh sách chất lượng từ video đầu playlist
    formats = list_formats(first_video_url)
    if not formats:
        print("❌ Không tìm thấy chất lượng MP4 có audio (progressive).")
        exit(1)

    print("🎬 Danh sách chất lượng video (chọn 1):")
    for i, f in enumerate(formats):
        print(f"{i+1}. {f['label']}  (format_id: {f['format_id']})")

    # Vòng lặp nhập hợp lệ
    while True:
        try:
            choice = int(input("\nChọn chất lượng (1,2,3,...): ").strip())
            if 1 <= choice <= len(formats):
                break
            else:
                print("Chọn số trong danh sách.")
        except ValueError:
            print("Vui lòng nhập số nguyên hợp lệ.")

    chosen = formats[choice - 1]
    print(f"\n📌 Bạn chọn: {chosen['label']} (ID: {chosen['format_id']})\n")

    download_playlist(playlist_url, chosen["format_id"])
