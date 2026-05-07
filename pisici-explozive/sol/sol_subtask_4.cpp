// Subtask 4: no restrictions — O(N) DP.
#include <iostream>
#include <vector>
using namespace std;

void solve()
{
    int n;
    cin >> n;
    vector<char> cards(n);
    for (auto &c : cards)
        cin >> c;
    bool a = false, b = false;
    for (int i = n - 1; i >= 0; i--)
    {
        bool na, nb;
        switch (cards[i])
        {
        case 'E':
            na = a;
            nb = b;
            break;
        case 'A':
            na = !b;
            nb = !b;
            break;
        default:
            na = true;
            nb = a || b;
            break;
        }
        a = na;
        b = nb;
    }
    cout << (a ? 1 : 2) << '\n';
}

int main()
{
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int t;
    cin >> t;
    while (t--)
        solve();
}
