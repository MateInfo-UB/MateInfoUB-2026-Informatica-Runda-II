// DROPs twice at (4,4) without moving — second DROP hits an occupied cell.
// Manager: "Tried to drop a block when the board already had a block at (4, 4)"
#include <iostream>
using namespace std;
int main()
{
    cout << "DROP" << endl;
    cout << "DROP" << endl;
    cout << "STOP" << endl;
    return 0;
}
