import cv2
import numpy as np
import time
import uiautomator2 as u2
import copy

# ==========================================
# ⚡ 1. KONEKSI SISTEM (TANGAN & MATA)
# ==========================================
print("Menghubungkan ke HP melalui Uiautomator2...")
try:
    d = u2.connect() 
    print("✅ Perangkat Terhubung & Siap Tempur!\n")
except Exception as e:
    print(f"❌ Gagal terhubung: {e}")
    exit()

# ==========================================
# 🎯 2. KALIBRASI PAPAN GAME
# ==========================================
START_X = 163
START_Y = 876
GAP_X   = 150
GAP_Y   = 150
ROWS = 6
COLS = 6

# ==========================================
# 👁️ 3. MATA AI (VISION SYSTEM)
# ==========================================
def get_screen_fast():
    """Mengambil screenshot langsung dari memory secepat kilat."""
    return d.screenshot(format='opencv')

def extract_state_fast(image):
    """Membaca warna bola menggunakan sampel 5x5 piksel (Anti-Silau)."""
    grid_ids = []
    known_colors = []
    
    for r in range(ROWS):
        row_ids = []
        for c in range(COLS):
            x = int(START_X + (c * GAP_X))
            y = int(START_Y + (r * GAP_Y))
            
            # Ambil area 5x5 piksel di tengah bola
            y1, y2 = max(0, y-2), min(image.shape[0], y+3)
            x1, x2 = max(0, x-2), min(image.shape[1], x+3)
            patch = image[y1:y2, x1:x2]
            
            # Hitung rata-rata warna untuk membuang efek glare/bayangan
            b, g, r_col = np.mean(patch, axis=(0, 1))
            color_array = np.array([b, g, r_col], dtype=int)
            
            color_id = -1
            for i, known_c in enumerate(known_colors):
                # Toleransi Jarak Manhattan (Toleransi 65 cocok untuk warna rata-rata)
                if np.sum(np.abs(color_array - known_c)) < 65: 
                    color_id = i + 1
                    break
            
            if color_id == -1:
                if np.sum(color_array) < 40: # Jika area gelap (Kosong/Hitam)
                    color_id = 0 
                else:
                    known_colors.append(color_array)
                    color_id = len(known_colors)
            row_ids.append(color_id)
        grid_ids.append(row_ids)
    return grid_ids

# ==========================================
# 🧠 4. OTAK AI (STRATEGY & LOOKAHEAD)
# ==========================================
def simulate_gravity(grid, path):
    """Simulasi Fisika: Membayangkan bola jatuh setelah kombo dihancurkan."""
    future_grid = copy.deepcopy(grid)
    
    for r, c in path:
        future_grid[r][c] = -1 # -1 = Ruang hampa sementara
        
    for c in range(COLS):
        remaining_balls = [future_grid[r][c] for r in range(ROWS) if future_grid[r][c] not in (-1, 0)]
        missing_space = ROWS - len(remaining_balls)
        
        # Sisa ruang diisi angka 0 (Bola acak yang belum diketahui)
        new_column = [0] * missing_space + remaining_balls
        
        for r in range(ROWS):
            future_grid[r][c] = new_column[r]
            
    return future_grid

def get_all_paths(grid, limit_depth=10):
    """Mencari semua kemungkinan jalur di papan."""
    all_paths = []
    
    def dfs(r, c, color_id, current_path, visited):
        current_path.append((r, c))
        visited[r][c] = True

        if len(current_path) >= 2:
            all_paths.append(current_path[:])

        if len(current_path) < limit_depth: 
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
                
    return all_paths

def find_smartest_path(grid):
    """Menganalisis langkah terbaik saat ini + potensi di masa depan."""
    start_time = time.time()
    current_paths = get_all_paths(grid, limit_depth=10)
    
    if not current_paths:
        return []
        
    # Ambil 8 jalur terpanjang saja untuk disimulasikan (Menghemat waktu mikir)
    current_paths.sort(key=len, reverse=True)
    top_options = current_paths[:8]
    
    best_overall_score = 0
    best_path_to_take = []
    
    for path in top_options:
        current_score = len(path)
        
        # INSTAN KILL: Jika kombo di depan mata sudah 10+, sikat langsung!
        if current_score >= 10:
            print(f"[OTAK AI] JACKPOT INSTAN ({current_score} Bola)!")
            return path
            
        future_board = simulate_gravity(grid, path)
        future_paths = get_all_paths(future_board, limit_depth=6) # Ramal sedikit saja
        
        future_score = 0
        if future_paths:
            future_score = max(len(p) for p in future_paths)
            
        # Rumus Nilai = Papan Sekarang + (80% Potensi Papan Masa Depan)
        total_score = current_score + (future_score * 0.8)
        
        if total_score > best_overall_score:
            best_overall_score = total_score
            best_path_to_take = path
            
    end_time = time.time()
    print(f"[OTAK AI] Strategi disiapkan dalam {round((end_time - start_time)*1000, 2)} ms!")
    return best_path_to_take

# ==========================================
# 🦾 5. TANGAN AI (MANUAL TOUCH CONTROL)
# ==========================================
def execute_swipe_precise(path):
    """Mengeksekusi pergerakan jari yang presisi & anti-putus."""
    if len(path) < 2:
        return

    print(f"🏆 EKSEKUSI: Menghubungkan {len(path)} Bola!")

    # 1. TEMPELKAN JARI DI BOLA PERTAMA
    start_r, start_c = path[0]
    first_x = int(START_X + (start_c * GAP_X))
    first_y = int(START_Y + (start_r * GAP_Y))
    d.touch.down(first_x, first_y)
    time.sleep(0.03) 

    # 2. GESER KE BOLA-BOLA SELANJUTNYA
    for r, c in path[1:]:
        target_x = int(START_X + (c * GAP_X))
        target_y = int(START_Y + (r * GAP_Y))
        d.touch.move(target_x, target_y)
        
        # JEDA KRUSIAL: Membiarkan game mendeteksi jari bot di atas bola
        time.sleep(0.04) 

    # 3. ANGKAT JARI
    last_x = int(START_X + (path[-1][1] * GAP_X))
    last_y = int(START_Y + (path[-1][0] * GAP_Y))
    d.touch.up(last_x, last_y)

# ==========================================
# 🔄 6. MESIN UTAMA (GAME LOOP)
# ==========================================
if __name__ == "__main__":
    print("🚀 BOT DOTS GRANDMASTER AKTIF!")
    print("Tekan Ctrl+C di terminal untuk menghentikan bot.\n")
    time.sleep(1)
    
    while True:
        try:
            print("-" * 45)
            img = get_screen_fast()
            
            if img is not None:
                grid = extract_state_fast(img)
                
                # Cek apakah papan sedang aktif (tidak semuanya warna hitam/0)
                if any(any(cell != 0 for cell in row) for row in grid):
                    path = find_smartest_path(grid)
                    
                    if len(path) >= 2:
                        execute_swipe_precise(path)
                        # Jeda 0.2 detik membiarkan bola meledak & bola baru jatuh
                        time.sleep(0.2)
                    else:
                        time.sleep(0.05)
                else:
                    # Jika papan hitam semua (mungkin sedang loading/animasi besar)
                    time.sleep(0.1)
            
        except KeyboardInterrupt:
            print("\n🛑 Mematikan Mesin Bot...")
            # Wajib angkat jari saat bot dimatikan mendadak
            d.touch.up(START_X, START_Y) 
            break
        except Exception as e:
            print(f"⚠️ Terjadi error: {e}")
            d.touch.up(START_X, START_Y) 
            time.sleep(0.5)