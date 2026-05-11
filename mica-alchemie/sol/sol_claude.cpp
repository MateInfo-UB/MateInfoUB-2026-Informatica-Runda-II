// BFS/event-driven approach with input validation.
// Each element tracks how many prerequisites are still missing.
// A transition fires as soon as its counter hits 0.
// Complexity: O((T + N) * log(N)) due to map lookups.
#include <iostream>
#include <sstream>
#include <vector>
#include <map>
#include <set>
#include <queue>
#include <string>
using namespace std;

static bool valid_name(const string &s) {
    if (s.empty()) return false;
    for (char c : s)
        if (!((c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '-'))
            return false;
    return true;
}

// Parse one transition line. Dies with an error message on any format violation.
// Returns {prereqs, result}.
static pair<vector<string>, string> parse_transition(const string &line, int lineno) {
    auto die = [&](const string &msg) {
        cerr << "Invalid input on line " << lineno << ": " << msg
             << " (line: \"" << line << "\")\n";
        exit(1);
    };

    istringstream ss(line);
    vector<string> prereqs;
    string result;
    string tok;

    // Expect: ELEMENT ('+' ELEMENT)* '=>' ELEMENT
    bool expect_elem = true;   // next token must be an element
    bool arrow_seen  = false;

    while (ss >> tok) {
        if (arrow_seen) {
            // After '=>': exactly one element, nothing else
            if (!valid_name(tok))
                die("invalid element name '" + tok + "' after '=>'");
            result = tok;
            if (ss >> tok)
                die("unexpected token '" + tok + "' after result element");
            goto done;
        }
        if (expect_elem) {
            if (!valid_name(tok))
                die("invalid element name '" + tok + "'");
            prereqs.push_back(tok);
            expect_elem = false;
        } else {
            if (tok == "+") {
                expect_elem = true;
            } else if (tok == "=>") {
                arrow_seen = true;
                expect_elem = false;  // next is result
            } else {
                die("expected '+' or '=>', got '" + tok + "'");
            }
        }
    }

    done:
    if (result.empty())
        die("missing '=>' or result element");
    if (prereqs.empty())
        die("no prerequisites");

    // Check for duplicate prerequisites within this transition
    {
        set<string> seen;
        for (auto &p : prereqs)
            if (!seen.insert(p).second)
                die("element '" + p + "' appears twice as a prerequisite");
    }

    return {prereqs, result};
}

int main() {
    ios_base::sync_with_stdio(0);
    cin.tie(0);

    map<string, int> elem_to_id;
    vector<string> id_to_elem;

    auto get_id = [&](const string &s) -> int {
        auto [it, inserted] = elem_to_id.emplace(s, (int)id_to_elem.size());
        if (inserted) id_to_elem.push_back(s);
        return it->second;
    };

    // Reserve IDs 0-3 for the four base elements.
    get_id("apa"); get_id("aer"); get_id("pamant"); get_id("foc");

    int T;
    if (!(cin >> T)) { cerr << "Cannot read T\n"; return 1; }
    if (T < 1 || T > 20000) {
        cerr << "T=" << T << " out of range [1, 20000]\n"; return 1;
    }
    cin.ignore();

    vector<string> raw(T);
    vector<vector<int>> pre(T);
    vector<int> post(T);
    set<pair<set<string>, string>> seen_transitions;

    for (int i = 0; i < T; i++) {
        getline(cin, raw[i]);
        auto [prereqs, result] = parse_transition(raw[i], i + 2);

        // Check for duplicate (from_set, result) pair
        set<string> from_set(prereqs.begin(), prereqs.end());
        if (!seen_transitions.emplace(from_set, result).second) {
            cerr << "Duplicate transition on line " << i + 2
                 << ": \"" << raw[i] << "\"\n";
            return 1;
        }

        post[i] = get_id(result);
        for (auto &p : prereqs)
            pre[i].push_back(get_id(p));
    }

    if (!elem_to_id.count("piatra-filozofala")) {
        cerr << "piatra-filozofala never appears as a result\n";
        return 1;
    }

    int E = (int)id_to_elem.size();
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

    for (int i = 0; i < 4; i++) { owned[i] = true; q.push(i); }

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

    if (!owned[elem_to_id.at("piatra-filozofala")]) {
        cerr << "piatra-filozofala is not reachable from the base elements\n";
        return 1;
    }

    cout << sequence.size() << '\n';
    for (auto &s : sequence) cout << s << '\n';
    return 0;
}
