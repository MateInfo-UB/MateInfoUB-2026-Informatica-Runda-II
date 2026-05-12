// Bad solution: Fireboy can enter water cells freely (ignores water hazard).
#include <iostream>
#include <vector>
#include <queue>
#include <unordered_map>
#include <string>
#include <algorithm>
using namespace std;

int N, M;
vector<vector<string>> grid;

static inline long long encode(int bx, int by, int gx, int gy) {
    return ((long long)bx << 24) | ((long long)by << 16) | ((long long)gx << 8) | gy;
}

static inline bool is_door(const string& cell) {
    return cell.size() > 1 && cell[0] == 'U';
}

static inline string button_for(const string& door) {
    return "B" + door.substr(1);
}

static inline bool doors_valid(int bx, int by, int gx, int gy) {
    if (is_door(grid[bx][by]) && grid[gx][gy] != button_for(grid[bx][by])) return false;
    if (is_door(grid[gx][gy]) && grid[bx][by] != button_for(grid[gx][gy])) return false;
    return true;
}

static vector<tuple<int,int,char>> neighbors(int x, int y, const string& avoid) {
    static const int dx[] = {-1, 1, 0, 0, 0};
    static const int dy[] = { 0, 0, 1,-1, 0};
    static const char dc[] = {'U','D','R','L','.'};
    vector<tuple<int,int,char>> result;
    for (int i = 0; i < 5; i++) {
        int nx = x + dx[i], ny = y + dy[i];
        if (nx < 0 || nx >= N || ny < 0 || ny >= M) continue;
        const string& cell = grid[nx][ny];
        if (cell == "#") continue;
        // ignore the hazard for Fireboy (no water check)
        result.emplace_back(nx, ny, dc[i]);
    }
    (void)avoid;
    return result;
}

static vector<tuple<int,int,char>> neighbors_g(int x, int y) {
    static const int dx[] = {-1, 1, 0, 0, 0};
    static const int dy[] = { 0, 0, 1,-1, 0};
    static const char dc[] = {'U','D','R','L','.'};
    vector<tuple<int,int,char>> result;
    for (int i = 0; i < 5; i++) {
        int nx = x + dx[i], ny = y + dy[i];
        if (nx < 0 || nx >= N || ny < 0 || ny >= M) continue;
        const string& cell = grid[nx][ny];
        if (cell == "#" || cell == "F") continue;
        result.emplace_back(nx, ny, dc[i]);
    }
    return result;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    cin >> N >> M;
    grid.assign(N, vector<string>(M));

    int bx = -1, by = -1, gx = -1, gy = -1;
    for (int i = 0; i < N; i++)
        for (int j = 0; j < M; j++) {
            cin >> grid[i][j];
            if (grid[i][j] == "B") { bx = i; by = j; }
            else if (grid[i][j] == "G") { gx = i; gy = j; }
        }

    struct Parent { long long prev; char bm, gm; };
    unordered_map<long long, Parent> parent;
    parent.reserve(1 << 16);

    long long start = encode(bx, by, gx, gy);
    parent[start] = {-1, 0, 0};

    queue<long long> q;
    q.push(start);

    long long found = -1;
    while (!q.empty() && found == -1) {
        long long cur = q.front(); q.pop();
        int cbx = (cur >> 24) & 0xFF;
        int cby = (cur >> 16) & 0xFF;
        int cgx = (cur >>  8) & 0xFF;
        int cgy =  cur        & 0xFF;

        if (grid[cbx][cby] == "IB" && grid[cgx][cgy] == "IG") {
            found = cur;
            break;
        }

        for (auto [nbx, nby, bm] : neighbors(cbx, cby, "")) {
            for (auto [ngx, ngy, gm] : neighbors_g(cgx, cgy)) {
                if (!doors_valid(nbx, nby, ngx, ngy)) continue;
                long long ns = encode(nbx, nby, ngx, ngy);
                if (parent.count(ns)) continue;
                parent[ns] = {cur, bm, gm};
                q.push(ns);
            }
        }
    }

    if (found == -1) { cout << "Not great!\n"; return 0; }

    string b_path, g_path;
    long long state = found;
    while (parent[state].prev != -1) {
        auto& p = parent[state];
        b_path += p.bm;
        g_path += p.gm;
        state = p.prev;
    }
    reverse(b_path.begin(), b_path.end());
    reverse(g_path.begin(), g_path.end());

    cout << b_path.size() << '\n' << b_path << '\n' << g_path << '\n';
    return 0;
}
