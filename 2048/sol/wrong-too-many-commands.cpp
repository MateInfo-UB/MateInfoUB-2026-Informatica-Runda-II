// Issues 20001 LEFT commands (all count toward the 20000 limit).
// Manager: "Too many moves"
#include <iostream>
using namespace std;
int main()
{
    for (int i = 0; i < 20001; i++)
        cout << "LEFT" << endl;
    cout << "STOP" << endl;
    return 0;
}
