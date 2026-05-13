#include <signal.h>

#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <string>
#include <vector>
#include <fstream>
#include <stdexcept>
#include <regex>
#include <iostream>
#include <set>
#include <sstream>

using namespace std;

const bool DEBUG = false;

struct InvalidTransition : public runtime_error
{
    InvalidTransition(const string &message) : runtime_error(message) {}
};

struct InvalidConfiguration : public runtime_error
{
    InvalidConfiguration(const string &message) : runtime_error(message) {}
};

class Simulator
{
    /// Adding ` ` as a separator between items, sorted lexicographically.
    map<string, set<string>> transitions;
    set<string> currently_available;

public:
    Simulator() : currently_available({"apa", "foc", "pamant", "aer"})
    {
    }

    bool is_valid_word(const string &s)
    {
        for (auto i : s)
            if ((i > 'z' || i < 'a') && i != '-' && (i > '9' || i < '0'))
                return false;
        if (s.size() == 0)
            return false;
        return true;
    }

    pair<set<string>, string> ParseTransition(const string &line)
    {
        set<string> from;
        string to;
        stringstream parser(line);

        bool last_was_plus = 1, last_was_from = 0, last_was_arrow = 0;
        string act;
        while (parser >> act)
        {
            if (last_was_plus)
            {
                if (!is_valid_word(act))
                    throw InvalidTransition("\'" + act + "\' is not a valid word");
                if (from.count(act))
                    throw InvalidTransition("\'" + act + "\' appears twice in a transition");
                from.insert(act);
                last_was_from = 1, last_was_plus = 0;
            }
            else if (last_was_from)
            {
                if (act == "+")
                    last_was_from = 0, last_was_plus = 1;
                else if (act == "=>")
                    last_was_from = 0, last_was_arrow = 1;
                else
                    throw InvalidTransition("Unexpected \'" + act + '\'');
            }
            else if (last_was_arrow)
            {
                if (!is_valid_word(act))
                    throw InvalidTransition('\'' + act + "\' is not a valid word");
                to = act;
                last_was_arrow = 0;
            }
            else
                throw InvalidTransition("Cannot have \'" + act + "\' after the target");
        }

        if (last_was_arrow || last_was_from || last_was_plus)
            throw InvalidTransition("Unexpected end of the line");

        return {from, to};
    }

    string EncodeFromSet(const set<string> &from_set)
    {
        if (from_set.empty())
            throw InvalidTransition("Empty prerequisite set");
        string from;
        for (auto i : from_set)
            from += i + " + ";
        from.resize(from.size() - 3);
        return from;
    }

    void ReadPossibleTransitions(istream &in)
    {
        int N;
        in >> N;
        in.ignore();

        while (N--)
        {
            string s;
            getline(in, s);
            auto [from_set, to] = ParseTransition(s);
            string from = EncodeFromSet(from_set);
            if (transitions[from].count(to))
            {
                throw InvalidConfiguration("Cannot have twice \'" + from + " => " + to + '\'');
            }
            transitions[from].insert(to);
        }
    }

    bool IsWinning() const
    {
        return currently_available.count("piatra-filozofala");
    }

    void RunPlayerTransition(const string &line)
    {
        auto [from_set, to] = ParseTransition(line);
        for (auto s : from_set)
            if (!currently_available.count(s))
                throw InvalidTransition("Tried to use \'" + s + "\', but it isn't available yet");

        string from = EncodeFromSet(from_set);
        if (!transitions[from].count(to))
            throw InvalidTransition("The specified transition does not exist!");

        currently_available.insert(to);
    }
};

const int MAX_INSTRUCTIONS = 200'000;

int main(int argc, char **argv)
{
    if (argc != 4)
    {
        std::cerr << "Usage: correttore <input> <correct output> <test output>"
                  << std::endl;
        return 1;
    }
    std::ifstream test_in(argv[1]);
    std::ifstream test_ok(argv[2]);
    std::ifstream test_out(argv[3]);

    try
    {
        Simulator simulator;
        simulator.ReadPossibleTransitions(test_in);

        int moves;
        if (!(test_out >> moves))
            throw InvalidTransition("Could not read number of moves");
        if (moves < 0 || moves > MAX_INSTRUCTIONS)
            throw InvalidTransition("Number of moves " + to_string(moves) + " out of range [0, " + to_string(MAX_INSTRUCTIONS) + "]");
        test_out.ignore();

        string line;
        for (int i = 0; i < moves; i++)
        {
            line.clear();
            while (line.empty())
            {
                if (!getline(test_out, line))
                    throw InvalidTransition("Unexpected end of output (expected more moves)");
            }

            simulator.RunPlayerTransition(line);
        }

        if (simulator.IsWinning())
        {
            cout << "1.0" << endl;
            cerr << "Ok" << endl;
        }
        else
        {
            cout << "0.0" << endl;
            cerr << "Not in a winning state" << endl;
        }
    }
    catch (const InvalidConfiguration &e)
    {
        cout << "0.0" << endl;
        cerr << "Invalid initial configuration, error parsing it: " << e.what() << endl;
    }
    catch (const InvalidTransition &e)
    {
        cout << "0.0" << endl;
        cerr << "Invalid move: " << e.what() << endl;
    }
    catch (const exception &e)
    {
        cout << "0.0" << endl;
        cerr << "Generic error: " << e.what() << endl;
    }
}
