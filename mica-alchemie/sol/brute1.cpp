// Brute force 1: repeated passes over all transitions.
// Complexity: O(T^2 * avg_prereqs) in the worst case.
#include <bits/stdc++.h>
using namespace std;

int main()
{
    ios_base::sync_with_stdio(0);
    cin.tie(0);

    int T;
    cin >> T;
    cin.ignore();

    vector<string> raw(T);
    vector<vector<string>> pre(T);
    vector<string> post(T);

    for (int i = 0; i < T; i++)
    {
        getline(cin, raw[i]);
        stringstream ss(raw[i]);
        string tok;
        vector<string> toks;
        while (ss >> tok)
            toks.push_back(tok);
        post[i] = toks.back();
        for (int j = 0; j + 2 < (int)toks.size(); j += 2)
            pre[i].push_back(toks[j]);
    }

    set<string> owned = {"apa", "aer", "pamant", "foc"};
    vector<string> sequence;

    bool changed = true;
    while (changed)
    {
        changed = false;
        for (int i = 0; i < T; i++)
        {
            if (owned.count(post[i]))
                continue;
            bool ok = true;
            for (auto &p : pre[i])
                if (!owned.count(p))
                {
                    ok = false;
                    break;
                }
            if (ok)
            {
                owned.insert(post[i]);
                sequence.push_back(raw[i]);
                changed = true;
            }
        }
    }

    cout << sequence.size() << '\n';
    for (auto &s : sequence)
        cout << s << '\n';
    return 0;
}
