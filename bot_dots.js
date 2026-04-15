// 1. Izin Akses Layar
if (!requestScreenCapture()) {
    toastLog("Izin rekam layar ditolak!");
    exit();
}

toastLog("Bot ULTIMATE SPEED Aktif!");
sleep(3000); 

// =================================================================
// 🎯 AREA KALIBRASI (KUNCI UTAMA)
// =================================================================
const startX = 160; // X Pusat bola kiri-atas
const startY = 880; // Y Pusat bola kiri-atas
const gapX = 155;   // Jarak Kanan (Pusat ke Pusat)
const gapY = 155;   // Jarak Bawah (Pusat ke Pusat)
const rows = 6;
const cols = 6;
// =================================================================
// ⚙️ PENGATURAN SKOR TINGGI & AKURASI SWIPE
// =================================================================
const COLOR_TOLERANCE = 20; // Dilonggarkan agar lebih sensitif terhadap warna yang sama
const SWIPE_SPEED = 60;     // Kecepatan stabil untuk akurasi sambungan

function getStableGrid() {
    let grid = [];
    while (true) {
        let img1 = captureScreen();
        let c1 = images.pixel(img1, startX, startY); 
        sleep(100); 
        let img2 = captureScreen();
        let c2 = images.pixel(img2, startX, startY);
        
        if (c1 === c2) {
            for (let r = 0; r < rows; r++) {
                let row = [];
                for (let c = 0; c < cols; c++) {
                    row.push(images.pixel(img2, startX + (c * gapX), startY + (r * gapY)));
                }
                grid.push(row);
            }
            break;
        }
    }
    return grid;
}

// FUNGSI INTI: Mencari jalur paling panjang di seluruh papan
function findTheAbsoluteBestPath(grid) {
    let absoluteBestPath = [];
    
    // Cek setiap sel sebagai titik awal
    for (let r = 0; r < rows; r++) {
        for (let c = 0; c < cols; c++) {
            let color = grid[r][c];
            
            // Abaikan jika warnanya hitam (background)
            if (colors.isSimilar(color, colors.BLACK, 40)) continue;

            let visited = Array(rows).fill(0).map(() => Array(cols).fill(false));
            let currentMaxPath = [];

            // Jalankan pencarian mendalam (DFS) untuk sel ini
            function dfs(currR, currC, path) {
                visited[currR][currC] = true;
                path.push({r: currR, c: currC});

                if (path.length > currentMaxPath.length) {
                    currentMaxPath = path.slice();
                }

                let dr = [-1, 1, 0, 0];
                let dc = [0, 0, -1, 1];

                for (let i = 0; i < 4; i++) {
                    let nr = currR + dr[i];
                    let nc = currC + dc[i];

                    if (nr >= 0 && nr < rows && nc >= 0 && nc < cols && !visited[nr][nc]) {
                        if (colors.isSimilar(grid[nr][nc], color, COLOR_TOLERANCE)) {
                            dfs(nr, nc, path);
                        }
                    }
                }

                // Backtracking agar bisa mencoba jalur lain dari titik yang sama
                path.pop();
                visited[currR][currC] = false;
            }

            dfs(r, c, []);

            // Bandingkan dengan hasil terbaik dari sel-sel sebelumnya
            if (currentMaxPath.length > absoluteBestPath.length) {
                absoluteBestPath = currentMaxPath;
            }
        }
    }
    return absoluteBestPath;
}

function executeSwipe(path) {
    if (path.length < 2) return;

    let points = [];
    // Titik awal (Double press untuk stabilitas)
    points.push([startX + (path[0].c * gapX), startY + (path[0].r * gapY)]);

    for (let i = 0; i < path.length; i++) {
        points.push([startX + (path[i].c * gapX), startY + (path[i].r * gapY)]);
    }

    // Titik akhir (Double press agar tidak lepas)
    points.push([startX + (path[path.length-1].c * gapX), startY + (path[path.length-1].r * gapY)]);

    let durasi = Math.max(250, path.length * SWIPE_SPEED);
    gesture.apply(null, [durasi].concat(points)); 
    
    log("Mengeksekusi Jalur Terpanjang: " + path.length + " BOLA!");
    sleep(durasi + 350); 
}

// === LOOP UTAMA ===
while (true) {
    let grid = getStableGrid();
    let bestPath = findTheAbsoluteBestPath(grid);
    
    if (bestPath.length >= 2) {
        executeSwipe(bestPath);
    } else {
        sleep(50);
    }
}