#include <bits/stdc++.h>
using namespace std;

int n;
string s;
int fr[30];

int main() {
    cin >> n;
    cin >> s;

    int sol = 0;

    for(int i = 0; i < n; i++) {
        for(int j = i; j < n; j++) {
            for(int c = 0; c < 26; c++) {
                fr[c] = 0;
            }

            for(int k = i; k <= j; k++) {
                fr[s[k] - 'a']++;
            }

            int mn = 1e9;
            int mx = 0;
            int cnt = 0;

            for(int c = 0; c < 26; c++) {
                if(fr[c] > 0) {
                    cnt++;
                    if(fr[c] < mn) {
                        mn = fr[c];
                    }
                    if(fr[c] > mx) {
                        mx = fr[c];
                    }
                }
            }

            if(cnt >= 2) {
                if(mx - mn > sol) {
                    sol = mx - mn;
                }
            }
        }
    }

    cout << sol;

}