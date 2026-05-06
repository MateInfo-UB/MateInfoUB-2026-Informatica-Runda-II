// Subtask 3: no S cards — game is deterministic (no player ever has a choice).
// Simulate state directly: track whether current player wins from each position.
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

    // wins_normal / wins_forced: does current player win from this suffix?
    bool wins_normal = false, wins_forced = false;
    for (int i = n - 1; i >= 0; i--)
    {
        bool wn, wf;
        if (cards[i] == 'E')
        {
            wn = wins_normal;
            wf = wins_forced;
        }
        else
        { // A: cascade — both turn types end, opponent becomes forced
            wn = wf = !wins_forced;
        }
        wins_normal = wn;
        wins_forced = wf;
    }
    cout << (wins_normal ? 1 : 2) << '\n';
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
