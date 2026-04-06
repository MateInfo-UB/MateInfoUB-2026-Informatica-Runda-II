#include <iostream>
#include <vector>
#include <queue>
#include <unordered_set>
#include <algorithm>
#include <tuple>
#include <cassert>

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

string bfs(int start_b_x, int start_b_y, int start_g_x, int start_g_y) {
    queue<State> q;
    unordered_set<State> visited;
    
    State initial = {start_b_x, start_b_y, start_g_x, start_g_y, "", ""};
    q.push(initial);
    visited.insert(initial);
    
    while (!q.empty()) {
        State current = q.front();
        q.pop();
        
        if (check_state_win(current.b_x, current.b_y, current.g_x, current.g_y)) {
            return current.b_path + "\n" + current.g_path;
        }
        
        auto b_neighbors = compute_cell_nei(current.b_x, current.b_y, "A");
        auto g_neighbors = compute_cell_nei(current.g_x, current.g_y, "F");
        
        for (auto [new_b_x, new_b_y, b_move] : b_neighbors) {
            for (auto [new_g_x, new_g_y, g_move] : g_neighbors) {
                if (!check_doors_valid(new_b_x, new_b_y, new_g_x, new_g_y)) {
                    continue;
                }
                
                State new_state = {new_b_x, new_b_y, new_g_x, new_g_y, 
                                  current.b_path + b_move, 
                                  current.g_path + g_move};
                
                if (visited.find(new_state) == visited.end()) {
                    visited.insert(new_state);
                    q.push(new_state);
                }
            }
        }
    }
    
    return "Not great!";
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
    
    string result = bfs(b_x, b_y, g_x, g_y);
    
    if (result == "Not great!") {
        cout << result << endl;
    } else {
        size_t pos = result.find('\n');
        string b_path = result.substr(0, pos);
        string g_path = result.substr(pos + 1);
        cout << b_path.length() << endl;
        cout << b_path << endl;
        cout << g_path << endl;
    }
    
    return 0;
}