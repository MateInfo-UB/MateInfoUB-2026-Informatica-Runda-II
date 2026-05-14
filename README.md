# MateInfoUB-2026-Informatica-Runda-II

## Testare

Problemele sunt compilate și testate cu `task-maker-rust`, îl puteți găsi [aici](https://github.com/olimpiadi-informatica/task-maker-rust).

Daca intampinati erori de permisiune cănd rulați `task-maker-rust`, este posibil să fie legate de [acest articol](https://ubuntu.com/blog/ubuntu-23-10-restricted-unprivileged-user-namespaces).


export TM_CC_STD_VERSION=c++20

## Fișiere de intrare cu mai mult de 10 teste

`task-maker-rust` generează fișierele ca `input0.txt`, `input1.txt`, ..., `input19.txt`, care nu se sortează corect când există mai mult de 9 teste. Rulați comenzile de mai jos din directorul problemei pentru a le redenumi în `input-fixed/input00.txt`, ..., `input-fixed/input19.txt`.

**Bash:**
```bash
mkdir -p input-fixed && for f in input/input*.txt; do n="${f#input/input}"; n="${n%.txt}"; printf -v p "%02d" "$n"; cp "$f" "input-fixed/input${p}.txt"; done
mkdir -p output-fixed && for f in output/output*.txt; do n="${f#output/output}"; n="${n%.txt}"; printf -v p "%02d" "$n"; cp "$f" "output-fixed/output${p}.txt"; done
```

**Fish:**
```fish
mkdir -p input-fixed; for f in input/input*.txt; set n (string replace -r 'input/input(.*)\.txt' '$1' $f); cp $f (printf "input-fixed/input%02d.txt" $n); end
mkdir -p output-fixed; for f in output/output*.txt; set n (string replace -r 'output/output(.*)\.txt' '$1' $f); cp $f (printf "output-fixed/output%02d.txt" $n); end
```
