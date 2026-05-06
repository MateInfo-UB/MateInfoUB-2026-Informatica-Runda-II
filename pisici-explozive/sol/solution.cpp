#include <vector>
#include <iostream>
using namespace std;

int main()
{
    ios_base::sync_with_stdio(0);
    cin.tie(0);

    int T;
    cin >> T;

    while (T--)
    {
        int N;
        cin >> N;

        vector<char> elems(N);
        for (auto &c : elems)
        {
            cin >> c;
        }

        // liber[i] -> Next element i is, do I win?
        // atacat[i] -> Next element is i, I am attacked. Do I win?
        vector<int> liber(N + 1), atacat(N + 1);

        for (int i = N - 1; i >= 0; i--)
        {
            if (elems[i] == 'S')
            {
                // Always win: if the next state is winning I go there, otherwise
                // I let the other play.
                liber[i] = 1;
                atacat[i] = atacat[i + 1] || liber[i + 1];
            }
            else if (elems[i] == 'E')
            {
                liber[i] = liber[i + 1];
                atacat[i] = atacat[i + 1];
            }
            else if (elems[i] == 'A')
            {
                liber[i] = atacat[i] = !atacat[i + 1];
            }
            else
            {
                throw runtime_error("Unexpected character");
            }
        }

        cout << 2 - liber[0] << '\n';
    }
}