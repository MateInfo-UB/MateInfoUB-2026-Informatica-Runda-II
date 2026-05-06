// Subtask 1: only S cards — player 1 can always stop immediately, so always wins.
#include <iostream>
#include <string>
using namespace std;

int main()
{
    int t, n;
    string line;
    cin >> t;
    while (t--)
    {
        cin >> n;
        getline(cin >> ws, line);
        cout << "1\n";
    }
}
