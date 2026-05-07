// Subtask 2: N <= 20 — recursive brute-force, no memoization.
#include <iostream>
#include <vector>
using namespace std;

int n;
vector<char> cards;

bool solve(int top, int forced)
{
    if (top == n)
        return false;
    char c = cards[top];
    if (c == 'E')
        return solve(top + 1, forced);
    if (c == 'A')
        return !solve(top + 1, 1);
    // S
    if (forced)
        return solve(top + 1, 0) || solve(top + 1, 1);
    else
        return solve(top + 1, 0) || !solve(top + 1, 0);
}

void solve_case()
{
    cin >> n;
    cards.resize(n);
    for (auto &c : cards)
        cin >> c;
    cout << (solve(0, 0) ? 1 : 2) << '\n';
}

int main()
{
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int t;
    cin >> t;
    while (t--)
        solve_case();
}
