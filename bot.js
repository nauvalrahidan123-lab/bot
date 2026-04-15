/**
 * ============================================================
 *  DOTS / MATCH-3 BOT  —  AutoX.js / Auto.js
 *  Versi : 2.0.0  (Rhino ES5 Compatible)
 *  Target: Speedrun Mode | Anti-Xiaomi Palm-Rejection
 *  Algo  : DFS (max 15 bola) + RGB Toleransi 15
 *  Fix   : Semua sintaks ES6+ diganti ES5 agar jalan di Rhino
 * ============================================================
 */

// ─────────────────────────────────────────────────────────────
//  ZONA KALIBRASI
// ─────────────────────────────────────────────────────────────
var CONFIG = {
    startX          : 160,
    startY          : 880,
    gapX            : 155,
    gapY            : 155,
    rows            : 6,
    cols            : 6,
    COLOR_TOLERANCE : 15,
    MIN_BRIGHTNESS  : 40,
    MAX_PATH_LEN    : 15,
    ANIM_WAIT_MS    : 100,
    LOOP_DELAY_MS   : 80,
    MIN_GESTURE_MS  : 100,
    MS_PER_STEP     : 40,
    MAX_ITERATIONS  : 0
};

var BACKGROUND_COLORS = [
    [0,   0,   0  ],
    [20,  20,  20 ],
    [30,  30,  30 ],
    [240, 240, 240],
    [255, 255, 255]
];
 
var DIRECTIONS = [
    [-1,  0],
    [ 1,  0],
    [ 0, -1],
    [ 0,  1]
];
 
// ─────────────────────────────────────────────────────────────
//  FLAG STOP — diubah oleh listener tombol Volume Down
// ─────────────────────────────────────────────────────────────
var _stopFlag = false;
 
// ─────────────────────────────────────────────────────────────
//  HELPERS
// ─────────────────────────────────────────────────────────────
 
function cellToScreen(r, c) {
    return {
        x: CONFIG.startX + c * CONFIG.gapX,
        y: CONFIG.startY + r * CONFIG.gapY
    };
}
 
function intToRGB(colorInt) {
    return {
        r: (colorInt >> 16) & 0xFF,
        g: (colorInt >>  8) & 0xFF,
        b:  colorInt        & 0xFF
    };
}
 
function getBrightness(r, g, b) {
    return (r * 299 + g * 587 + b * 114) / 1000;
}
 
function isBackground(r, g, b) {
    if (getBrightness(r, g, b) < CONFIG.MIN_BRIGHTNESS) {
        return true;
    }
    for (var i = 0; i < BACKGROUND_COLORS.length; i++) {
        var bg   = BACKGROUND_COLORS[i];
        var dist = Math.sqrt(
            Math.pow(r - bg[0], 2) +
            Math.pow(g - bg[1], 2) +
            Math.pow(b - bg[2], 2)
        );
        if (dist < 25) {
            return true;
        }
    }
    return false;
}
 
function colorSimilar(c1, c2, tol) {
    var a = intToRGB(c1);
    var b = intToRGB(c2);
    return (
        Math.abs(a.r - b.r) <= tol &&
        Math.abs(a.g - b.g) <= tol &&
        Math.abs(a.b - b.b) <= tol
    );
}
 
// ─────────────────────────────────────────────────────────────
//  BACA GRID
// ─────────────────────────────────────────────────────────────
 
function readGrid(img) {
    var grid = [];
    for (var r = 0; r < CONFIG.rows; r++) {
        grid[r] = [];
        for (var c = 0; c < CONFIG.cols; c++) {
            var pos   = cellToScreen(r, c);
            var color = images.pixel(img, pos.x, pos.y);
            var rgb   = intToRGB(color);
            if (isBackground(rgb.r, rgb.g, rgb.b)) {
                grid[r][c] = null;
            } else {
                grid[r][c] = color;
            }
        }
    }
    return grid;
}
 
// ─────────────────────────────────────────────────────────────
//  DFS
// ─────────────────────────────────────────────────────────────
 
var _bestPath    = [];
var _visited     = {};
var _targetColor = 0;
var _grid        = null;
 
function _dfs(r, c, path) {
    if (path.length >= CONFIG.MAX_PATH_LEN) {
        return;
    }
    if (path.length > _bestPath.length) {
        _bestPath = [];
        for (var k = 0; k < path.length; k++) {
            _bestPath.push({ r: path[k].r, c: path[k].c });
        }
    }
    for (var d = 0; d < DIRECTIONS.length; d++) {
        var nr  = r + DIRECTIONS[d][0];
        var nc  = c + DIRECTIONS[d][1];
        if (nr < 0 || nr >= CONFIG.rows) continue;
        if (nc < 0 || nc >= CONFIG.cols) continue;
        var key = nr + "," + nc;
        if (_visited[key])            continue;
        if (_grid[nr][nc] === null)   continue;
        if (!colorSimilar(_grid[nr][nc], _targetColor, CONFIG.COLOR_TOLERANCE)) continue;
        _visited[key] = true;
        path.push({ r: nr, c: nc });
        _dfs(nr, nc, path);
        path.pop();
        delete _visited[key];
    }
}
 
function dfsFind(grid, startR, startC) {
    if (grid[startR][startC] === null) return [];
    _bestPath    = [];
    _visited     = {};
    _targetColor = grid[startR][startC];
    _grid        = grid;
    _visited[startR + "," + startC] = true;
    var path = [{ r: startR, c: startC }];
    _dfs(startR, startC, path);
    return _bestPath;
}
 
function findBestPath(grid) {
    var best = [];
    for (var r = 0; r < CONFIG.rows; r++) {
        for (var c = 0; c < CONFIG.cols; c++) {
            if (grid[r][c] === null) continue;
            var path = dfsFind(grid, r, c);
            if (path.length > best.length) {
                best = path;
            }
            if (best.length >= CONFIG.MAX_PATH_LEN) {
                return best;
            }
        }
    }
    return best.length >= 2 ? best : null;
}
 
// ─────────────────────────────────────────────────────────────
//  EKSEKUSI SWIPE
// ─────────────────────────────────────────────────────────────
 
function executePath(path) {
    var points = [];
    for (var i = 0; i < path.length; i++) {
        var pos = cellToScreen(path[i].r, path[i].c);
        points.push([pos.x, pos.y]);
    }
    var duration = Math.max(
        CONFIG.MIN_GESTURE_MS,
        path.length * CONFIG.MS_PER_STEP
    );
    gesture(duration, points);
    sleep(CONFIG.ANIM_WAIT_MS);
}
 
// ─────────────────────────────────────────────────────────────
//  LOOP UTAMA
// ─────────────────────────────────────────────────────────────
 
function mainLoop() {
    var iterations  = 0;
    var noMoveCount = 0;
 
    log("Bot Dots dimulai! Tekan Volume Down untuk berhenti.");
    toast("Bot Dots aktif");
 
    while (!_stopFlag) {
 
        if (CONFIG.MAX_ITERATIONS > 0 && iterations >= CONFIG.MAX_ITERATIONS) {
            log("Selesai " + iterations + " iterasi.");
            break;
        }
 
        // Screenshot
        var img = captureScreen();
        if (!img) {
            log("Gagal screenshot, retry...");
            sleep(300);
            continue;
        }
 
        // Baca grid & bebaskan memori
        var grid = readGrid(img);
        img.recycle();
 
        // Cari jalur terbaik
        var path = findBestPath(grid);
 
        if (!path) {
            noMoveCount++;
            log("Tidak ada jalur valid (" + noMoveCount + "x)");
            if (noMoveCount >= 5) {
                log("Board refill? Tunggu 1 detik...");
                sleep(1000);
                noMoveCount = 0;
            } else {
                sleep(CONFIG.LOOP_DELAY_MS + 100);
            }
            continue;
        }
 
        noMoveCount = 0;
        log("Path " + path.length + " bola | [" + path[0].r + "," + path[0].c + "]");
        executePath(path);
 
        iterations++;
        sleep(CONFIG.LOOP_DELAY_MS);
    }
 
    log("Bot berhenti. Total: " + iterations + " gerakan.");
    toast("Bot selesai. " + iterations + " gerakan.");
}
 
// ─────────────────────────────────────────────────────────────
//  ENTRY POINT
// ─────────────────────────────────────────────────────────────
 
// Minta izin screen capture
if (!requestScreenCapture()) {
    toast("Izin screen capture ditolak!");
    log("ERROR: Izin screen capture tidak diberikan.");
    exit();
}
sleep(1000);
 
// Daftarkan listener Volume Down untuk stop bot
// events.observeKey() adalah API resmi AutoX.js
events.observeKey();
events.onKeyDown("volume_down", function (event) {
    log("Volume Down ditekan — menghentikan bot...");
    toast("Menghentikan bot...");
    _stopFlag = true;
});
 
// Jalankan bot di thread terpisah
threads.start(function () {
    mainLoop();
});