#include <bits/stdc++.h>
using namespace std;

int n;
string s;

int main() {
    cin >> n;
    cin >> s;
    int sol = 0;
    for(char mare = 'a'; mare <= 'z'; mare++) {
        for(char mica = 'a'; mica <= 'z'; mica++) {
            if(mare == mica) {
                continue;
            }
            int pref = 0;
            int minPref = 0;
            int bestStart = 1e9;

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
                    int val = pref - bestStart;
                    if(val > sol) {
                        sol = val;
                    }
                }
                if(pref < minPref) {
                    minPref = pref;
                }
            }
        }
    }
    cout << sol;
}