#include <bits/stdc++.h>
using namespace std;

int n;
string s;

int calc(char mare, char mica) {
    int pref = 0;
    int minPref = 0;
    int bestStart = 1e9;
    int sol = 0;

    for(int i = 0; i < n; i++) {
        if(s[i] == mica) {
            if(minPref < bestStart) {
                bestStart = minPref;
            }
            pref--;
        } else if(s[i] == mare) {
            pref++;
        }

        if(bestStart != 1e9) {
            if(pref - bestStart > sol) {
                sol = pref - bestStart;
            }
        }

        if(pref < minPref) {
            minPref = pref;
        }
    }

    return sol;
}

int main() {
    cin >> n;
    cin >> s;

    char a = 0, b = 0;

    for(int i = 0; i < n; i++) {
        if(a == 0) {
            a = s[i];
        } else if(s[i] != a && b == 0) {
            b = s[i];
        }
    }

    int sol = max(calc(a, b), calc(b, a));

    cout << sol;

}