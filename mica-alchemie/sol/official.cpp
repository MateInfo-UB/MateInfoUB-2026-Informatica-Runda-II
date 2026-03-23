#include <iostream>
#include <vector>
#include <set>
#include <map>
#include <assert.h>
#include <functional>
using namespace std;

int main()
{
    ios_base::sync_with_stdio(0);
    cin.tie(0);

    // Map from the element's string to the element's id.
    map<string, int> element_to_id;
    vector<string> id_to_element;

    // Map from an element to all the transitions which depend on it.
    vector<vector<int>> element_to_transitions;

    // The number of items not generated yet for a transition.
    vector<int> items_not_generated_yet;

    // Whether an element was generated or not.
    vector<int> is_generated;

    // Elements in the left side of a transition.
    vector<vector<int>> transition_pre;

    // Target of a transition.
    vector<int> transition_post;

    auto GetElementId = [&](string elem)
    {
        if (element_to_id.count(elem))
            return element_to_id[elem];
        int id = element_to_id.size();
        element_to_id[elem] = id;
        id_to_element.push_back(elem);
        element_to_transitions.push_back(vector<int>());
        is_generated.push_back(false);
        return id;
    };

    auto ReadElement = [&]()
    {
        string s;
        cin >> s;
        assert(s != "+" && s != "=>");
        return GetElementId(s);
    };

    int T;
    cin >> T;

    for (int transition_id = 0; transition_id < T; transition_id++)
    {
        vector<int> pre;
        pre.push_back(ReadElement());
        string sep;
        while (true)
        {
            cin >> sep;
            if (sep == "=>")
                break;
            assert(sep == "+");
            pre.push_back(ReadElement());
        }
        int post = ReadElement();

        transition_pre.push_back(pre);
        transition_post.push_back(post);
        items_not_generated_yet.push_back(pre.size());
        for (auto elem : pre)
            element_to_transitions[elem].push_back(transition_id);
    }

    assert(element_to_id.count("piatra-filozofala"));
    vector<int> transitions;

    function<void(int)> Solve = [&](int elem)
    {
        assert(!is_generated[elem]);
        is_generated[elem] = 1;
        for (auto tranz : element_to_transitions[elem])
        {
            items_not_generated_yet[tranz]--;
            if (items_not_generated_yet[tranz] == 0 && !is_generated[transition_post[tranz]])
            {
                transitions.push_back(tranz);
                Solve(transition_post[tranz]);
            }
        }
    };

    Solve(GetElementId("apa"));
    Solve(GetElementId("aer"));
    Solve(GetElementId("foc"));
    Solve(GetElementId("pamant"));

    assert(is_generated[GetElementId("piatra-filozofala")]);
    cout << transitions.size() << '\n';
    for (auto tranz : transitions)
    {
        cout << id_to_element[transition_pre[tranz][0]];
        for (int i = 1; i < (int)transition_pre[tranz].size(); i++)
            cout << " + " << id_to_element[transition_pre[tranz][i]];
        cout << " => " << id_to_element[transition_post[tranz]] << '\n';
    }

    return 0;
}