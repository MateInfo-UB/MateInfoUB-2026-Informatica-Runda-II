#include <iostream>
#include <set>
#include <string>
#include <vector>
using namespace std;

vector<string> split(const string &s, const string &sep)
{
    vector<string> parts;
    size_t start = 0, pos;
    while ((pos = s.find(sep, start)) != string::npos)
    {
        parts.push_back(s.substr(start, pos - start));
        start = pos + sep.size();
    }
    parts.push_back(s.substr(start));
    return parts;
}

int main()
{
    ios_base::sync_with_stdio(0);
    cin.tie(0);

    int R;
    cin >> R;
    cin.ignore();

    vector<string> lines(R);
    for (int i = 0; i < R; i++)
        getline(cin, lines[i]);

    set<string> available = {"apa", "aer", "pamant", "foc"};
    vector<bool> used(R, false);
    vector<string> result;

    bool progress = true;
    while (progress && !available.count("piatra-filozofala"))
    {
        progress = false;
        for (int i = 0; i < R; i++)
        {
            if (used[i])
                continue;

            auto arrow = lines[i].find(" => ");
            string lhs = lines[i].substr(0, arrow);
            string rhs = lines[i].substr(arrow + 4);

            bool ok = true;
            for (auto &prereq : split(lhs, " + "))
                if (!available.count(prereq)) { ok = false; break; }

            if (ok)
            {
                used[i] = true;
                available.insert(rhs);
                result.push_back(lines[i]);
                progress = true;
            }
        }
    }

    cout << result.size() << '\n';
    for (auto &l : result)
        cout << l << '\n';
}
