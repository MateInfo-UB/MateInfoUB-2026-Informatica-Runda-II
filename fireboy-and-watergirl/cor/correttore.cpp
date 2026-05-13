#include <signal.h>

#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <string>
#include <vector>
#include <fstream>
#include <stdexcept>
#include <regex>
#include <iostream>
#include <set>

using namespace std;

const bool DEBUG = false;

struct InvalidMove : public runtime_error
{
    InvalidMove(const string &message) : runtime_error(message) {}
};

struct InvalidMap : public runtime_error
{
    InvalidMap(const string &message) : runtime_error(message) {}
};

class Simulator
{
    vector<vector<bool>> is_wall, is_door, is_button, is_fire, is_water;
    vector<vector<pair<int, int>>> tunnel;

    int N, M;
    int b_x, b_y, g_x, g_y;
    int b_exit_x, b_exit_y, g_exit_x, g_exit_y;

    pair<int, int> compute_delta(int x, int y, char m)
    {
        if (m == '.')
            return {x, y};
        else if (m == 'D' && x + 1 < N)
            return {x + 1, y};
        else if (m == 'U' && x > 0)
            return {x - 1, y};
        else if (m == 'L' && y > 0)
            return {x, y - 1};
        else if (m == 'R' && y + 1 < M)
            return {x, y + 1};
        else
            throw InvalidMove("Cannot move from (" + to_string(x) + ", " + to_string(y) + ") with \'" + m + "\'");
    }

public:
    Simulator(const vector<vector<string>> &matrix)
    {
        N = matrix.size();
        M = matrix[0].size();
        b_x = g_x = b_exit_x = g_exit_x = -1;

        is_wall = is_door = is_button = is_fire = is_water = vector<vector<bool>>(N, vector<bool>(M));
        tunnel = vector<vector<pair<int, int>>>(N, vector<pair<int, int>>(M, {-1, -1}));

        map<int, pair<int, int>> id_to_button, id_to_door;

        for (int i = 0; i < N; i++)
        {
            for (int j = 0; j < M; j++)
            {
                auto &s = matrix[i][j];
                if (s == "G")
                {
                    if (g_x != -1)
                        throw InvalidMap("Cannot have two 'G' cells");
                    g_x = i, g_y = j;
                }
                else if (s == "B")
                {
                    if (b_x != -1)
                        throw InvalidMap("Cannot have two 'B' cells");
                    b_x = i, b_y = j;
                }
                else if (s == "#")
                    is_wall[i][j] = true;
                else if (s == "IB")
                {
                    if (b_exit_x != -1)
                        throw InvalidMap("Cannot have two 'IB'");
                    b_exit_x = i, b_exit_y = j;
                }
                else if (s == "IG")
                {
                    if (g_exit_x != -1)
                        throw InvalidMap("Cannot have two 'IG'");
                    g_exit_x = i, g_exit_y = j;
                }
                else if (s == "A")
                    is_water[i][j] = true;
                else if (s == "F")
                    is_fire[i][j] = true;
                else if (s[0] == 'U')
                {
                    int nr = stoi(s.substr(1));
                    if (id_to_door.count(nr))
                        throw InvalidMap("Cannot have two doors of id " + to_string(nr));
                    id_to_door[nr] = {i, j};
                    is_door[i][j] = 1;
                }
                else if (s[0] == 'B')
                {
                    int nr = stoi(s.substr(1));
                    if (id_to_button.count(nr))
                        throw InvalidMap("Cannot have two buttons of id " + to_string(nr));
                    id_to_button[nr] = {i, j};
                    is_button[i][j] = 1;
                }
                else if (s != ".")
                    throw InvalidMap("Invalid cell: '" + s + "'");
            }
        }

        for (auto [id, button] : id_to_button)
        {
            if (!id_to_door.count(id))
                throw InvalidMap("There is a button with id " + to_string(id) + " but no door");
            auto door = id_to_door[id];
            tunnel[button.first][button.second] = door;
            tunnel[door.first][door.second] = button;
        }
        if (id_to_button.size() != id_to_door.size())
            throw InvalidMap("There are not the same number of buttons as doors");
    }

    /// Throws an exception if the move fails.
    void move_players(char move_b, char move_g)
    {
        // cerr << "State before move: B: (" << b_x << ' ' << b_y << "), g: (" << g_x << ' ' << g_y << ")\n";
        // cerr << "Move was: B:" << move_b << " G:" << move_g << '\n';
        auto [new_b_x, new_b_y] = compute_delta(b_x, b_y, move_b);
        auto [new_g_x, new_g_y] = compute_delta(g_x, g_y, move_g);

        // Land in fire or water.
        if (is_water[new_b_x][new_b_y])
            throw InvalidMove("Cannot move fireboy in water");
        if (is_fire[new_g_x][new_g_y])
            throw InvalidMove("Cannot move watergirl in fire");

        // Land in wall.
        if (is_wall[new_b_x][new_b_y] || is_wall[new_g_x][new_g_y])
            throw InvalidMove("Cannot move players in the wall");

        // Try to move in a closed door.
        if (is_door[new_b_x][new_b_y] && tunnel[new_b_x][new_b_y] != make_pair(new_g_x, new_g_y))
            throw InvalidMove("Fireboy cannot be on a door if watergirl isn't on the button");
        if (is_door[new_g_x][new_g_y] && tunnel[new_g_x][new_g_y] != make_pair(new_b_x, new_b_y))
            throw InvalidMove("Watergirl cannot be on a door if fireboy isn't on the button");

        // Ok.
        b_x = new_b_x, b_y = new_b_y;
        g_x = new_g_x, g_y = new_g_y;
    }

    bool is_win() const
    {
        return b_x == b_exit_x && b_y == b_exit_y && g_x == g_exit_x && g_y == g_exit_y;
    }
};

const int MAX_INSTRUCTIONS = 200'000;

int main(int argc, char **argv)
{
    if (argc != 4)
    {
        std::cerr << "Usage: correttore <input> <correct output> <test output>"
                  << std::endl;
        return 1;
    }
    std::ifstream test_in(argv[1]);
    std::ifstream test_ok(argv[2]);
    std::ifstream test_out(argv[3]);

    try
    {
        // Read the simulator.
        int N, M;
        test_in >> N >> M;
        vector<vector<string>> input_matrix(N, vector<string>(M));
        for (auto &lin : input_matrix)
            for (auto &c : lin)
                test_in >> c;

        Simulator simulator(input_matrix);

        int moves;
        if (!(test_out >> moves))
            throw InvalidMove("Could not read number of moves");
        string b_moves, g_moves;

        if (moves < 0 || moves > MAX_INSTRUCTIONS)
            throw InvalidMove("Number of moves " + to_string(moves) + " out of range [0, " + to_string(MAX_INSTRUCTIONS) + "]");

        if (moves > 0)
            test_out >> b_moves >> g_moves;

        if (moves != (int)b_moves.size() || moves != (int)g_moves.size())
            throw InvalidMove("Invalid input: Size of the moves doesn't match");

        for (int i = 0; i < moves; i++)
            simulator.move_players(b_moves[i], g_moves[i]);

        if (simulator.is_win())
        {
            cout << "1.0" << endl;
            cerr << "Ok" << endl;
        }
        else
        {
            cout << "0.0" << endl;
            cerr << "Not in a winning state" << endl;
        }
    }
    catch (const InvalidMap &e)
    {
        cout << "0.0" << endl;
        cerr << "Invalid initial map, error parsing it: " << e.what() << endl;
    }
    catch (const InvalidMove &e)
    {
        cout << "0.0" << endl;
        cerr << "Invalid move: " << e.what() << endl;
    }
    catch (const exception &e)
    {
        cout << "0.0" << endl;
        cerr << e.what() << endl;
    }
}
