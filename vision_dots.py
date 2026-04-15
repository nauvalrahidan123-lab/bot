import subprocess
import cv2
import numpy as np
import time

ADB_PATH = r"C:\Program Files (x86)\Minimal ADB and Fastboot\adb.exe"

# ==========================================
# 🎯 HASIL KALIBRASI OTOMATIS (MILIKMU)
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
    """Mata AI: Mengubah gambar menjadi matriks angka"""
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
    """Otak AI: Mencari jalur bola terpanjang (Greedy DFS)"""
    print("\n[OTAK AI] Sedang memikirkan langkah terbaik...")
    start_time = time.time()
    
    best_path = []
    
    def dfs(r, c, color_id, current_path, visited):
        nonlocal best_path
        current_path.append((r, c))
        visited[r][c] = True

        # Jika jalur ini lebih panjang dari rekor sebelumnya, simpan!
        if len(current_path) > len(best_path):
            best_path = current_path[:]

        # Cek ke Atas, Bawah, Kiri, Kanan
        dr = [-1, 1, 0, 0]
        dc = [0, 0, -1, 1]

        for i in range(4):
            nr, nc = r + dr[i], c + dc[i]
            if 0 <= nr < ROWS and 0 <= nc < COLS and not visited[nr][nc]:
                if grid[nr][nc] == color_id:
                    dfs(nr, nc, color_id, current_path, visited)

        # Backtracking
        current_path.pop()
        visited[r][c] = False

    # Coba mulai dari setiap bola di papan
    for r in range(ROWS):
        for c in range(COLS):
            color = grid[r][c]
            if color != 0: # Abaikan background hitam
                visited = [[False]*COLS for _ in range(ROWS)]
                dfs(r, c, color, [], visited)
                
    end_time = time.time()
    print(f"[OTAK AI] Selesai berpikir dalam {round((end_time - start_time)*1000, 2)} ms!")
    return best_path

if __name__ == "__main__":
    print("Menganalisis papan game...")
    img = get_screen()
    if img is not None:
        grid = extract_state(img)
        
        # Cetak Matriks
        for row in grid:
            print(row)
            
        # Panggil Otak AI
        path = find_best_path(grid)
        
        print(f"\n🏆 JALUR TERBAIK DITEMUKAN: {len(path)} BOLA!")
        
        # Ubah posisi matriks (Baris, Kolom) kembali menjadi koordinat X,Y di layar HP
        real_coordinates = []
        for (r, c) in path:
            x = START_X + (c * GAP_X)
            y = START_Y + (r * GAP_Y)
            real_coordinates.append((x, y))
            
        print("Urutan Geseran Jari (X, Y):")
        for i, coord in enumerate(real_coordinates):
            print(f"Langkah {i+1}: Geser ke {coord}")
            
    else:
        print("Gagal mengambil screenshot.")