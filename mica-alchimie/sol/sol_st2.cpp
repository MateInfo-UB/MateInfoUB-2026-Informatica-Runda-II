#include <iostream>
#include <queue>
#include <set>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;

int main()
{
    ios_base::sync_with_stdio(0);
    cin.tie(0);

    int R;
    cin >> R;
    cin.ignore();

    // prereq -> list of lines that use it (k=1, so one prereq per line)
    unordered_map<string, vector<string>> from;

    for (int i = 0; i < R; i++)
    {
        string line;
        getline(cin, line);
        auto arrow = line.find(" => ");
        string prereq = line.substr(0, arrow);
        from[prereq].push_back(line);
    }

    set<string> available = {"apa", "aer", "pamant", "foc"};
    queue<string> q;
    for (auto &s : available)
        q.push(s);

    vector<string> result;

    while (!q.empty())
    {
        string elem = q.front();
        q.pop();

        for (auto &line : from[elem])
        {
            auto arrow = line.find(" => ");
            string res = line.substr(arrow + 4);
            if (!available.count(res))
            {
                available.insert(res);
                result.push_back(line);
                q.push(res);
            }
        }
    }

    cout << result.size() << '\n';
    for (auto &l : result)
        cout << l << '\n';
}
