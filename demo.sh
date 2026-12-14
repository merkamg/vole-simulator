#!/bin/bash
# Video demo: runs every required program in order. Press Enter for the next one.
cd "$(dirname "$0")"

step() {
  echo
  read -r -p ">>> Enter: $1 " _
  clear
  echo "\$ $2"
  eval "$2"
}

clear
echo "COE101 - Vole Machine Simulator - canli demo"

# A) 3 public sample programs
step "Ornek 1 (toplama, --trace)"        "cat samples/sample1_add.txt"
step "Ornek 1 calistir"                  "python3 vole.py samples/sample1_add.txt --trace"
step "Ornek 2 (float + 4 cikti modu)"    "cat samples/sample2_output.txt"
step "Ornek 2 calistir"                  "python3 vole.py samples/sample2_output.txt"
step "Ornek 3 (hatali dosya)"            "cat samples/sample3_errors.txt"
step "Ornek 3 calistir"                  "python3 vole.py samples/sample3_errors.txt"

# B) at least 3 of our own tests (one with --trace)
step "Rol A testi: dolayli LOAD/STORE ve OUTPUT (--trace)" "python3 vole.py tests/programs/test_a1_indirect_def.txt --trace"
step "Rol B testi: dongu ve ikiye tumleyen tasma"          "python3 vole.py tests/programs/test_b1_loop_twos_comp.txt"
step "Rol C testi: float8 toplama ve kesme"                "python3 vole.py tests/programs/test_c1_float8_ops.txt"
step "Ek test: float overflow"                             "python3 vole.py tests/programs/test_c2_float_overflow.txt"

# C) automatic test runner
step "Otomatik test kosucu" "python3 tests/run_tests.py 2>&1 | tail -25"

# D) git log (each member's commits)
step "Git log" "git log --format='%h  %an  %ad  %s' --date=format:'%d.%m %H:%M'"

echo
echo "Demo bitti."
