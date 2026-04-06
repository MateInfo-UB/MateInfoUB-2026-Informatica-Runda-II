#include <iostream>
#include <vector>
#include <unordered_set>
#include <algorithm>
#include <tuple>
#include <cassert>
#include <climits>

using namespace std;

struct State {
    int b_x, b_y, g_x, g_y;
    string b_path, g_path;
    
    bool operator==(const State &other) const {
        return b_x == other.b_x && b_y == other.b_y && 
               g_x == other.g_x && g_y == other.g_y;
    }
};

namespace std {
    template<> 
    struct hash<State> {
        size_t operator()(const State& s) const {
            return hash<int>()(s.b_x) ^ hash<int>()(s.b_y) ^ 
                   hash<int>()(s.g_x) ^ hash<int>()(s.g_y);
        }
    };
}

vector<vector<string>> matrix;
int N, M;
unordered_set<State> visited;
string best_b_path = "";
string best_g_path = "";
int min_steps = INT_MAX;

string button_for_door(const string& door) {
    assert(door[0] == 'U');
    return "B" + door.substr(1);
}

bool check_doors_valid(int b_x, int b_y, int g_x, int g_y) {
    if (matrix[b_x][b_y][0] == 'U' && matrix[g_x][g_y] != button_for_door(matrix[b_x][b_y])) {
        return false;
    }
    if (matrix[g_x][g_y][0] == 'U' && matrix[b_x][b_y] != button_for_door(matrix[g_x][g_y])) {
        return false;
    }
    return true;
}

bool check_state_win(int b_x, int b_y, int g_x, int g_y) {
    return matrix[g_x][g_y] == "IG" && matrix[b_x][b_y] == "IB";
}

vector<tuple<int, int, string>> compute_cell_nei(int x, int y, const string& avoid) {
    vector<tuple<int, int, string>> answer;
    vector<pair<int, string>> delta_list = {{-1, "U"}, {1, "D"}, {0, "R"}, {0, "L"}, {0, "."}};
    
    for (auto [dx, dir] : delta_list) {
        int dy = 0;
        if (dir == "R") dy = 1;
        else if (dir == "L") dy = -1;
        
        int new_x = x + dx;
        int new_y = y + dy;
        
        if (new_x < 0 || new_x >= N || new_y < 0 || new_y >= M) continue;
        if (matrix[new_x][new_y] == "#" || matrix[new_x][new_y] == avoid) continue;
        answer.emplace_back(new_x, new_y, dir);
    }
    return answer;
}

void backtrack(int b_x, int b_y, int g_x, int g_y, string b_path, string g_path) {
    State current = {b_x, b_y, g_x, g_y, b_path, g_path};
    
    if (visited.find(current) != visited.end()) {
        return;
    }
    visited.insert(current);
    
    if (check_state_win(b_x, b_y, g_x, g_y)) {
        if (b_path.length() < min_steps) {
            min_steps = b_path.length();
            best_b_path = b_path;
            best_g_path = g_path;
        }
        return;
    }
    
    if (b_path.length() >= min_steps) {
        return;
    }
    
    auto b_neighbors = compute_cell_nei(b_x, b_y, "A");
    auto g_neighbors = compute_cell_nei(g_x, g_y, "F");
    
    for (auto [new_b_x, new_b_y, b_move] : b_neighbors) {
        for (auto [new_g_x, new_g_y, g_move] : g_neighbors) {
            if (!check_doors_valid(new_b_x, new_b_y, new_g_x, new_g_y)) {
                continue;
            }
            
            backtrack(new_b_x, new_b_y, new_g_x, new_g_y, b_path + b_move, g_path + g_move);
        }
    }
}

int main() {
    cin >> N >> M;
    matrix.resize(N, vector<string>(M));
    
    int g_x = -1, g_y = -1, b_x = -1, b_y = -1;
    
    for (int i = 0; i < N; i++) {
        for (int j = 0; j < M; j++) {
            cin >> matrix[i][j];
            if (matrix[i][j] == "G") {
                g_x = i;
                g_y = j;
            } else if (matrix[i][j] == "B") {
                b_x = i;
                b_y = j;
            }
        }
    }
    
    backtrack(b_x, b_y, g_x, g_y, "", "");
    
    if (best_b_path.empty()) {
        cout << "Not great!" << endl;
    } else {
        cout << best_b_path.length() << endl;
        cout << best_b_path << endl;
        cout << best_g_path << endl;
    }
    
    return 0;
}