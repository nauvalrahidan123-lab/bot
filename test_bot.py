import subprocess
import cv2
import numpy as np
import time

# --- KUNCI SOLUSINYA ADA DI SINI ---
# Kita beritahu Python lokasi pasti aplikasi ADB di laptopmu
ADB_PATH = r"C:\Program Files (x86)\Minimal ADB and Fastboot\adb.exe"

def get_screen():
    """Fungsi Mata: Mengambil screenshot dari HP via ADB"""
    print("Mengambil screenshot...")
    try:
        # Gunakan ADB_PATH di sini
        command = f'"{ADB_PATH}" shell screencap -p'
        pipe = subprocess.Popen(command,
                                stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE,
                                shell=True)
        
        image_bytes, stderr = pipe.communicate()
        
        if pipe.returncode != 0:
             print(f"Error ADB: {stderr.decode()}")
             return None

        # Perbaikan karakter untuk Windows
        image_bytes = image_bytes.replace(b'\r\n', b'\n') 
        
        image_array = np.frombuffer(image_bytes, dtype=np.uint8)
        image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
        return image
    except Exception as e:
        print(f"Gagal memotret layar: {e}")
        return None

def swipe(x1, y1, x2, y2, duration=300):
    """Fungsi Tangan: Mengirim perintah geser"""
    print(f"Menggeser jari dari ({x1}, {y1}) ke ({x2}, {y2}) dalam {duration}ms")
    # Gunakan ADB_PATH di sini
    command = f'"{ADB_PATH}" shell input swipe {x1} {y1} {x2} {y2} {duration}'
    subprocess.run(command, shell=True)

# --- BLOK PENGUJIAN UTAMA ---
if __name__ == "__main__":
    print("=== Memulai Tes Koneksi PC ke HP ===")
    
    # 1. Tes Mata
    img = get_screen()
    if img is not None:
        print("Berhasil melihat layar! Menampilkan gambar...")
        scale_percent = 30 
        width = int(img.shape[1] * scale_percent / 100)
        height = int(img.shape[0] * scale_percent / 100)
        dim = (width, height)
        resized_img = cv2.resize(img, dim, interpolation = cv2.INTER_AREA)

        cv2.imshow("Mata AI - Layar HP", resized_img)
        cv2.waitKey(3000) 
        cv2.destroyAllWindows()
    else:
        print("Gagal melihat layar. Pastikan kabel data terhubung.")

    # 2. Tes Tangan
    print("Bersiap menguji gerakan (Pastikan layar HP menyala dan tidak terkunci)...")
    time.sleep(2) 
    
    # Menggeser layar dari bawah ke atas
    swipe(500, 800, 500, 300, duration=400)
    
    print("Tes selesai!")