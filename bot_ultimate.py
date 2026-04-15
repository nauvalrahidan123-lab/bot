import subprocess
import cv2
import numpy as np
import time
import uiautomator2 as u2

# --- KONEKSI TANGAN AI ---
print("Menghubungkan Tangan Uiautomator2 ke HP...")
d = u2.connect() 
print("Tangan Terhubung!")

# --- KUNCI ADB UNTUK MATA AI ---
ADB_PATH = r"C:\Program Files (x86)\Minimal ADB and Fastboot\adb.exe"

# ==========================================
# 🎯 HASIL KALIBRASI OTOMATIS
# ==========================================
START_X = 163
START_Y = 876
GAP_X   = 150
GAP_Y   = 150
ROWS = 6
COLS = 6
RADIUS = 30 

def get_screen():
    command = f'"{ADB_PATH}" shell screencap -p'
    pipe = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, shell=True)
    image_bytes, _ = pipe.communicate()
    image_bytes = image_bytes.replace(b'\r\n', b'\n') 
    return cv2.imdecode(np.frombuffer(image_bytes, np.uint8), cv2.IMREAD_COLOR)

def extract_state(image):
    grid_ids = []
    known_colors = []
    for r in range(ROWS):
        row_ids = []
        for c in range(COLS):
            x = int(START_X + (c * GAP_X))
            y = int(START_Y + (r * GAP_Y))
            
            y1, y2 = max(0, y - RADIUS), min(image.shape[0], y + RADIUS)
            x1, x2 = max(0, x - RADIUS), min(image.shape[1], x + RADIUS)
            roi = image[y1:y2, x1:x2]
            avg_bgr = cv2.mean(roi)[:3]
            color_array = np.array([avg_bgr[0], avg_bgr[1], avg_bgr[2]])
            
            color_id = -1
            for i, known_c in enumerate(known_colors):
                if np.linalg.norm(color_array - known_c) < 35:
                    color_id = i + 1
                    break
            
            if color_id == -1:
                if np.linalg.norm(color_array - np.array([0,0,0])) < 50:
                    color_id = 0 
                else:
                    known_colors.append(color_array)
                    color_id = len(known_colors)
            row_ids.append(color_id)
        grid_ids.append(row_ids)
    return grid_ids

def find_best_path(grid):
    best_path = []
    def dfs(r, c, color_id, current_path, visited):
        nonlocal best_path
        current_path.append((r, c))
        visited[r][c] = True

        if len(current_path) > len(best_path):
            best_path = current_path[:]

        dr = [-1, 1, 0, 0]
        dc = [0, 0, -1, 1]

        # Batasi maksimal 20 bola agar eksekusi gerakan tidak terlalu lama
        if len(current_path) < 20: 
            for i in range(4):
                nr, nc = r + dr[i], c + dc[i]
                if 0 <= nr < ROWS and 0 <= nc < COLS and not visited[nr][nc]:
                    if grid[nr][nc] == color_id:
                        dfs(nr, nc, color_id, current_path, visited)

        current_path.pop()
        visited[r][c] = False

    for r in range(ROWS):
        for c in range(COLS):
            color = grid[r][c]
            if color != 0: 
                visited = [[False]*COLS for _ in range(ROWS)]
                dfs(r, c, color, [], visited)
                
    return best_path

def execute_swipe(path):
    """Tangan AI: Melakukan geseran zig-zag SUPER KILAT"""
    if len(path) < 2:
        return
        
    real_coordinates = []
    for (r, c) in path:
        x = int(START_X + (c * GAP_X))
        y = int(START_Y + (r * GAP_Y))
        real_coordinates.append([x, y])

    print(f"⚡ Mengeksekusi Kombo {len(path)} Bola!")
    
    # ==========================================
    # ⚙️ PENGATURAN NITRO (KECEPATAN)
    # ==========================================
    # Semakin kecil angkanya, semakin gila kecepatannya. 
    # 0.05 = Super Kilat (Tapi rawan putus kombonya)
    # 0.15 = Sangat Cepat & Stabil (Rekomendasi)
    swipe_duration = 0.05
    
    # Eksekusi geseran
    d.swipe_points(real_coordinates, swipe_duration)
    
    # Jeda menunggu bola baru turun dari atas langit-langit game
    # Kurangi dari 0.4 detik menjadi 0.15 detik
    time.sleep(0.05)
# ==========================================
# 🔄 LOOP UTAMA (MESIN WAKTU)
# ==========================================
if __name__ == "__main__":
    print("\n🚀 BOT DOTS ULTIMATE AKTIF! Tekan Ctrl+C di terminal untuk berhenti.")
    time.sleep(1) # Beri waktu untuk bersiap
    
    while True:
        try:
            img = get_screen()
            if img is not None:
                grid = extract_state(img)
                path = find_best_path(grid)
                
                if len(path) >= 2:
                    execute_swipe(path)
                else:
                    print("Menunggu bola stabil...")
                    time.sleep(0.001)
            else:
                time.sleep(0.001)
        except KeyboardInterrupt:
            print("\nBot dimatikan oleh pengguna.")
            break
        except Exception as e:
            print(f"Terjadi error kecil: {e}")
            time.sleep(1)