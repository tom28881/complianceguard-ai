#!/bin/bash

# --- KONFIGURACE ---
MAX_LOOPS=100
COMPRESSION_INTERVAL=10   # Každých 10 kroků zkomprimovat paměť
MEMORY_FILE="AGENT_MEMORY.md"
TASKS_FILE="TASKS.md"
STANDARDS_FILE="STANDARDS.md"

# --- INICIALIZACE ---
touch "$MEMORY_FILE" "$TASKS_FILE"

# --- FUNKCE 1: KOMPRESE PAMĚTI (Garbage Collection) ---
# Zajišťuje, že agent udrží kontext i u velkých projektů
compress_memory() {
    echo "🧠 [SYSTEM] Spouštím kompresi paměti (Garbage Collection)..."
    cp "$MEMORY_FILE" "${MEMORY_FILE}.bak"
    
    claude \
      --dangerously-skip-permissions \
      -p "SYSTEM MAINTENANCE: Soubor '$MEMORY_FILE' je příliš dlouhý.
      1. Přečti ho celý.
      2. Zachovej sekci # AGENT MEMORY LOG a [INIT].
      3. Staré kroky (starší než 5) shrň do stručných bodů (např. '- [DONE] Architecture defined').
      4. Posledních 5 kroků ponech DETAILNÍ (včetně chyb a výstupů).
      5. PŘEPIŠ '$MEMORY_FILE' touto čistou verzí."
      
    echo "✅ [SYSTEM] Paměť optimalizována."
}

# --- FUNKCE 2: QUALITY GATE (Linter & Type Check) ---
# Nepustí agenta dál, pokud kód "smrdí"
run_quality_gate() {
    # Spouštíme jen pokud existují Python soubory
    if ls *.py >/dev/null 2>&1 || ls src/*.py >/dev/null 2>&1; then
        echo "🛡️ [GATE] Spouštím kontrolu kvality kódu..."
        
        # Check if tools installed
        if ! command -v ruff &> /dev/null; then pip install ruff mypy -q; fi

        # 1. Linter (Ruff)
        ruff check . > lint_report.txt 2>&1
        if [ $? -ne 0 ]; then
            echo "❌ Linter Failed. Zapisuji chyby do paměti."
            echo -e "\n[QUALITY GATE FAILURE] Ruff Linter Errors:\n$(cat lint_report.txt | head -n 20)" >> "$MEMORY_FILE"
            return 1
        fi

        # 2. Type Checker (Mypy)
        mypy . --ignore-missing-imports > type_report.txt 2>&1
        if [ $? -ne 0 ]; then
            echo "❌ Type Check Failed. Zapisuji chyby do paměti."
            echo -e "\n[QUALITY GATE FAILURE] Mypy Type Errors:\n$(cat type_report.txt | head -n 20)" >> "$MEMORY_FILE"
            return 1
        fi
        
        echo "✅ Quality Gate Passed (Code is clean)."
    fi
    return 0
}

# --- HLAVNÍ SMYČKA ---
count=1
echo "🚀 Spouštím Enterprise Autonomního Agenta (v3.0)..."

while [ $count -le $MAX_LOOPS ]; do
    echo "=================================================="
    echo "🔄 SMYČKA $count / $MAX_LOOPS - $(date +%H:%M:%S)"
    echo "=================================================="

    # 1. Kontrola hotovo
    if [ -f MISSION_COMPLETE ]; then
        echo "✅ Mise dokončena! (Nalezen soubor MISSION_COMPLETE)"
        break
    fi

    # 2. Komprese paměti (pokud je čas)
    if (( count % COMPRESSION_INTERVAL == 0 )); then
        compress_memory
    fi

    # 3. Quality Gate (pouze pokud už máme kód, kontrolujeme před dalším krokem)
    # Pokud selže, agent uvidí chybu v paměti v dalším kroku a musí ji opravit
    run_quality_gate

    # 4. EXEKUCE AGENTA
    # Zde kombinujeme Ultrathink s přísným dodržováním standardů
    claude \
      --dangerously-skip-permissions \
      --verbose \
      -p "KONTEXT: Jsi v kroku $count. Přečti '$TASKS_FILE', '$MEMORY_FILE' a '$STANDARDS_FILE'.
      
      TVŮJ CÍL: Profesionální, Enterprise-Grade Software.
      
      POKYNY:
      1. Pokud vidíš [QUALITY GATE FAILURE] v paměti, TVOU PRIORITOU JE OPRAVIT KÓD.
      2. Pokud začínáš, vytvoř ARCHITECTURE.md.
      3. Dodržuj cyklus: Plan -> Test -> Code -> Critique.
      4. Využívej 'perplexity_search' pro ověření best practices.
      
      Proveď JEDEN logický krok a aktualizuj '$MEMORY_FILE'."

    # 5. Bezpečnostní pauza
    if [ $? -ne 0 ]; then
        echo "⚠️ Claude CLI error. Restartuji za 5s..."
        sleep 5
    fi
    
    ((count++))
    sleep 3
done

if [ ! -f MISSION_COMPLETE ]; then
    echo "❌ Agent nedokončil misi v limitu cyklů."
fi