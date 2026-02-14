#include <iostream>
#include <array>
#include <assert.h>
using namespace std;

int main()
{
    array<array<int, 4>, 4> matrix = {};

    auto PushLeft = [&](int lin)
    {
        assert(matrix[lin][3] != 0);

        int col = 3;
        int to = 0;
        while (to < 3 && matrix[lin][to] > matrix[lin][col])
            to++;

        if (to == 3)
            return;

        if (matrix[lin][to] != matrix[lin][col])
        {
            assert(matrix[lin][to] == 0);
            cout << "LEFT" << endl;
            swap(matrix[lin][to], matrix[lin][col]);
            return;
        }

        while (to >= 0 && matrix[lin][col] == matrix[lin][to])
        {
            cout << "LEFT" << endl;
            matrix[lin][col] = 0;
            matrix[lin][to] *= 2;
            col = to;
            to--;
        }
    };

    while (matrix[0][0] != 8192)
    {
        cout << "DROP" << endl;
        // for (auto &v : matrix)
        // {
        //     for (auto i : v)
        //         cout << i << ' ';
        //     cout << '\n';
        // }
        // cout << "DROP" << endl;
        matrix[3][3] = 1;

        cout << "UP" << endl;
        int lin = 3;
        while (lin && matrix[lin - 1][3] == 0)
            swap(matrix[lin][3], matrix[lin - 1][3]), lin--;
        if (lin && matrix[lin - 1][3] == 1)
            matrix[lin - 1][3] = 2, matrix[lin][3] = 0, lin--;

        PushLeft(lin);

        while (lin && matrix[lin][0] == matrix[lin - 1][3])
        {
            assert(matrix[lin][1] == 0 && matrix[lin][2] == 0 && matrix[lin][3] == 0);
            cout << "RIGHT\nUP" << endl;
            matrix[lin - 1][3] *= 2;
            matrix[lin][0] = 0;
            lin--;
            PushLeft(lin);
        }
    }

    cout << "STOP" << endl;
    return 0;
}