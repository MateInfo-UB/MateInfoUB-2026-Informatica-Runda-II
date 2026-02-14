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
#include <random>
#include <array>
#include <iomanip>

using namespace std;

const int TARGET = 8192;
const double SCORE_DISCOUNT = 0.15;

struct Board
{
    array<array<int, 4>, 4> board;
    mt19937 rng;
    int testcase;
    int moves;

    Board(int testcase) : board{}, rng(testcase + 33), testcase(testcase), moves(0) {}

    bool PushLeft()
    {
        moves++;
        bool changed = false;
        for (int i = 0; i < 4; i++)
        {
            changed |= pushArrayLeft(board[i]);
        }
        return changed;
    }

    bool PushRight()
    {
        moves++;
        bool changed = false;
        for (int i = 0; i < 4; i++)
        {
            reverse(board[i].begin(), board[i].end());
            changed |= pushArrayLeft(board[i]);
            reverse(board[i].begin(), board[i].end());
        }
        return changed;
    }

    bool PushUp()
    {
        moves++;
        bool changed = false;
        for (int col = 0; col < 4; col++)
        {
            array<int, 4> arr;
            for (int row = 0; row < 4; row++)
            {
                arr[row] = board[row][col];
            }

            changed |= pushArrayLeft(arr);

            for (int row = 0; row < 4; row++)
            {
                board[row][col] = arr[row];
            }
        }
        return changed;
    }

    bool PushDown()
    {
        moves++;
        bool changed = false;
        for (int col = 0; col < 4; col++)
        {
            array<int, 4> arr;
            for (int row = 0; row < 4; row++)
            {
                arr[row] = board[row][col];
            }

            reverse(arr.begin(), arr.end());
            changed |= pushArrayLeft(arr);
            reverse(arr.begin(), arr.end());

            for (int row = 0; row < 4; row++)
            {
                board[row][col] = arr[row];
            }
        }
        return changed;
    }

    /// Pushes the array left, returns true if anything changes.
    bool pushArrayLeft(array<int, 4> &arr)
    {
        bool prev_is_mergable = false;
        int next_idx = 0;
        bool changed = false;

        for (int i = 0; i < 4; i++)
        {
            // Do nothing if we don't have anything.
            if (arr[i] == 0)
                continue;

            // We can merge with the last entry.
            if (prev_is_mergable && arr[i] == arr[next_idx - 1])
            {
                prev_is_mergable = false;
                arr[next_idx - 1] *= 2;
                changed = true;
            }
            else
            {
                // We just push left.
                changed |= (next_idx != i);
                arr[next_idx++] = arr[i];
                prev_is_mergable = true;
            }
        }

        // Clear the rest.
        for (int i = next_idx; i < 4; i++)
            arr[i] = 0;

        return changed;
    }

    pair<int, double> Score() const
    {
        int max_value = 0;
        for (int i = 0; i < 4; i++)
            for (int j = 0; j < 4; j++)
                max_value = max(max_value, board[i][j]);

        if (max_value >= TARGET)
            return {max_value, 1.};

        // TARGET / 2^k => 1 - k * SCORE_DISCOUNT.
        // max_value should be a power of 2.
        assert((max_value & (max_value - 1)) == 0);

        // Get the power of 2 of the ratio.
        int k = 31 - __builtin_clz(TARGET / max_value);
        assert((1 << k) == TARGET / max_value);

        return {max_value, max(0., 1. - k * SCORE_DISCOUNT)};
    }

    void DropNew()
    {
        if (board[3][3] != 0)
            throw runtime_error("Tried to drop a new block on a non-empty cell");

        board[3][3] = 1;
    }
};

int main(int argc, char **argv)
{
    signal(SIGPIPE, SIG_IGN);

    ifstream sample_in("input.txt");
    ofstream fifo_out(argv[2]);
    ifstream fifo_in(argv[1]);

    int testcase;
    sample_in >> testcase;

    Board board(testcase);

    try
    {
        while (true)
        {
            // Read the operation.
            string operation;
            fifo_in >> operation;

            // cerr << "Operation: " << operation << endl;

            if (operation == "STOP")
                break;
            else if (operation == "LEFT")
                board.PushLeft();
            else if (operation == "RIGHT")
                board.PushRight();
            else if (operation == "UP")
                board.PushUp();
            else if (operation == "DOWN")
                board.PushDown();
            else if (operation == "DROP")
            {
                if (board.board[3][3] != 0)
                {
                    cout << "0.0" << endl;
                    cerr << "Error: Tried to drop a block when the board already had a block at (4, 4)" << endl;
                    return 0;
                }
                board.DropNew();
            }
            else if (operation == "SHOW")
            {
                // Send back the board state.
                for (int i = 0; i < 4; i++)
                    for (int j = 0; j < 4; j++)
                        fifo_out << board.board[i][j] << " \n"[j == 3];
                fifo_out.flush();
            }
            else
                throw runtime_error("Unknown operation: " + operation);

            // cerr << "Board state after " << board.moves << " moves:" << endl;
            // for (int i = 0; i < 4; i++)
            //     for (int j = 0; j < 4; j++)
            //         cerr << board.board[i][j] << " \n"[j == 3];

            if (board.moves > 20000)
            {
                cout << "0.0" << endl;
                cerr << "Error: Too many moves" << endl;
                return 0;
            }
        }
    }
    catch (const exception &e)
    {
        cout << "0.0" << endl;
        cerr << "Error: " << e.what() << endl;
    }
    catch (...)
    {
        cout << "0.0" << endl;
        cerr << "Unknown error" << endl;
    }

    auto [max_value, score] = board.Score();
    cout << setprecision(5) << score << endl;
    cerr << "Finished the game in " << board.moves << " moves with a max value of " << max_value << " (target is  " << TARGET << ")." << endl;
}
