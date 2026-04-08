// Brute force 2: BFS/event-driven approach.
// Each element tracks how many of its prerequisites are still missing.
// When an element becomes available, it decrements the counter of all
// transitions that need it; a transition fires as soon as its counter hits 0.
// Complexity: O((T + N) * log(N)) due to map lookups.
#include <bits/stdc++.h>
using namespace std;

int main()
{
    ios_base::sync_with_stdio(0);
    cin.tie(0);

    map<string, int> elem_to_id;
    vector<string> id_to_elem;

    auto get_id = [&](const string& s) -> int {
        auto [it, inserted] = elem_to_id.emplace(s, (int)id_to_elem.size());
        if (inserted) id_to_elem.push_back(s);
        return it->second;
    };

    // Reserve IDs 0-3 for the four base elements.
    get_id("apa"); get_id("aer"); get_id("pamant"); get_id("foc");

    int T;
    cin >> T;
    cin.ignore();

    vector<string> raw(T);
    vector<vector<int>> pre(T);
    vector<int> post(T);

    for (int i = 0; i < T; i++) {
        getline(cin, raw[i]);
        stringstream ss(raw[i]);
        string tok;
        vector<string> toks;
        while (ss >> tok) toks.push_back(tok);
        post[i] = get_id(toks.back());
        for (int j = 0; j + 2 < (int)toks.size(); j += 2)
            pre[i].push_back(get_id(toks[j]));
    }

    int E = (int)id_to_elem.size();
    // For each element, the set of transitions that list it as a prerequisite.
    vector<vector<int>> dependents(E);
    vector<int> pending(T);

    for (int i = 0; i < T; i++) {
        pending[i] = (int)pre[i].size();
        for (int e : pre[i])
            dependents[e].push_back(i);
    }

    vector<bool> owned(E, false);
    queue<int> q;
    vector<string> sequence;

    for (int i = 0; i < 4; i++) {
        owned[i] = true;
        q.push(i);
    }

    while (!q.empty()) {
        int e = q.front(); q.pop();
        for (int tr : dependents[e]) {
            if (--pending[tr] == 0 && !owned[post[tr]]) {
                owned[post[tr]] = true;
                sequence.push_back(raw[tr]);
                q.push(post[tr]);
            }
        }
    }

    cout << sequence.size() << '\n';
    for (auto& s : sequence) cout << s << '\n';
    return 0;
}
