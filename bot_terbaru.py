import cv2
import numpy as np
import time
import uiautomator2 as u2

# ==========================================
# ⚡ KONEKSI TANGAN & MATA AI
# ==========================================
print("Menghubungkan ke HP melalui Uiautomator2...")
try:
    d = u2.connect() 
    print("✅ Perangkat Terhubung!")
except Exception as e:
    print(f"❌ Gagal terhubung: {e}")
    exit()

# ==========================================
# 🎯 HASIL KALIBRASI OTOMATIS
# ==========================================
START_X = 163
START_Y = 876
GAP_X   = 150
GAP_Y   = 150
ROWS = 6
COLS = 6

def get_screen_fast():
    """Mata AI: Screenshot ultra cepat langsung dari memory"""
    return d.screenshot(format='opencv')

def extract_state_fast(image):
    """Mata AI (V2): Mengambil sampel 5x5 piksel agar tahan pantulan cahaya/shadow"""
    grid_ids = []
    known_colors = []
    
    for r in range(ROWS):
        row_ids = []
        for c in range(COLS):
            x = int(START_X + (c * GAP_X))
            y = int(START_Y + (r * GAP_Y))
            
            # Ambil area kecil 5x5 di pusat bola (bukan 1 piksel, bukan juga 60x60)
            y1, y2 = max(0, y-2), min(image.shape[0], y+3)
            x1, x2 = max(0, x-2), min(image.shape[1], x+3)
            
            patch = image[y1:y2, x1:x2]
            
            # Hitung rata-rata warna di area 5x5 tersebut
            b, g, r_col = np.mean(patch, axis=(0, 1))
            color_array = np.array([b, g, r_col], dtype=int)
            
            color_id = -1
            for i, known_c in enumerate(known_colors):
                # Toleransi jarak ditingkatkan sedikit menjadi 65 karena kita memakai rata-rata
                if np.sum(np.abs(color_array - known_c)) < 65: 
                    color_id = i + 1
                    break
            
            if color_id == -1:
                if np.sum(color_array) < 40: # Background hitam
                    color_id = 0 
                else:
                    known_colors.append(color_array)
                    color_id = len(known_colors)
            row_ids.append(color_id)
        grid_ids.append(row_ids)
    return grid_ids

def find_best_path_fast(grid):
    """Otak AI: Mencari jalur dengan algoritma Greedy DFS"""
    start_time = time.time()
    best_path = []
    
    def dfs(r, c, color_id, current_path, visited):
        nonlocal best_path
        current_path.append((r, c))
        visited[r][c] = True

        if len(current_path) > len(best_path):
            best_path = current_path[:]

        # Limit 12 bola agar kombo cukup panjang tapi bot tidak mikir kelamaan
        if len(current_path) < 12: 
            dr = [-1, 1, 0, 0]
            dc = [0, 0, -1, 1]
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
                
                if len(best_path) >= 10: # Early exit jika ketemu 10 bola
                    return best_path
                
    return best_path

def execute_swipe_precise(path):
    """Tangan AI (V2): Anti-Putus & Anti-Motong Jalan (Manual Touch Control)"""
    if len(path) < 2:
        return

    print(f"🏆 JALUR TERBAIK DITEMUKAN: {len(path)} BOLA!")
    print("⚡ Menghubungkan bola dengan presisi...")

    # Koordinat bola pertama
    start_r, start_c = path[0]
    first_x = int(START_X + (start_c * GAP_X))
    first_y = int(START_Y + (start_r * GAP_Y))

    # 1. JARI MENEMPEL DI BOLA PERTAMA
    d.touch.down(first_x, first_y)
    
    # Beri jeda sangat singkat agar game merespons bola pertama ditekan
    time.sleep(0.03) 

    # 2. JARI MENGGESER KE BOLA SELANJUTNYA SATU PER SATU
    for r, c in path[1:]:
        target_x = int(START_X + (c * GAP_X))
        target_y = int(START_Y + (r * GAP_Y))
        
        # Gerakkan jari
        d.touch.move(target_x, target_y)
        
        # Jeda krusial: Memastikan hit-box bola mendaftar sentuhan bot (Anti-Putus)
        # Angka 0.04 - 0.06 detik adalah sweet-spot (Cepat tapi terdeteksi game)
        time.sleep(0.04) 

    # 3. JARI DIANGKAT (KOMBO SELESAI)
    # Gunakan koordinat terakhir untuk mengangkat jari
    last_x = int(START_X + (path[-1][1] * GAP_X))
    last_y = int(START_Y + (path[-1][0] * GAP_Y))
    d.touch.up(last_x, last_y)

# ==========================================
# 🔄 LOOP UTAMA (OTOMATIS BERMAIN)
# ==========================================
if __name__ == "__main__":
    print("\n🚀 BOT DOTS ULTIMATE TURBO (V2.0 PRESISI) AKTIF!")
    print("Tekan Ctrl+C di terminal untuk menghentikan bot.\n")
    time.sleep(1)
    
    while True:
        try:
            print("-" * 40)
            img = get_screen_fast()
            
            if img is not None:
                grid = extract_state_fast(img)
                
                # Hanya cetak log MATA AI jika berhasil dapat warna selain hitam
                if any(any(cell != 0 for cell in row) for row in grid):
                    print("[MATA AI] Membaca Papan...")
                    
                path = find_best_path_fast(grid)
                
                if len(path) >= 2:
                    execute_swipe_precise(path)
                    # Beri waktu bola meledak dan bola baru jatuh dari atas (0.2 detik)
                    time.sleep(0.2)
                else:
                    time.sleep(0.05)
            
        except KeyboardInterrupt:
            print("\n🛑 Bot dimatikan oleh pengguna.")
            
            # Wajib lepaskan sentuhan saat mati mendadak agar layar HP tidak "nyangkut"
            d.touch.up(START_X, START_Y) 
            break
        except Exception as e:
            print(f"⚠️ Terjadi error: {e}")
            d.touch.up(START_X, START_Y) # Reset jari jika error
            time.sleep(0.5)