# Persona 4 — LLVM / Codegen

Esta versión completa la parte de generación de código intermedio con LLVMLite.

## Funcionalidades implementadas

- IRGenerator encapsulado con módulo, builder y función actual.
- Scopes para variables locales y parámetros.
- Funciones LLVM reales con parámetros y retorno.
- Llamadas a funciones de usuario.
- Llamadas recursivas mediante declaración previa de firmas.
- `printf(expr);` y `print(expr);` como llamadas a `printf` externo de LLVM.
- Branches para `if/else`.
- Loops `while`, `for` y `do/while`.
- `switch/case/default` con `break`.
- Conversión implícita entre `int`, `float` y booleanos de condición.
- CLI para compilar un archivo `.mc`.

## Cómo correr

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python analisis.py examples/04_fibonacci.mc
```

Para generar un archivo `.ll`:

```bash
python analisis.py examples/07_integrated_all.mc > integrated.ll
```

## Validación rápida

```bash
for f in examples/*.mc; do
  echo "== $f"
  python analisis.py "$f" > /tmp/out.ll
done
```

## Commits sugeridos

1. `feat: add switch AST nodes`
2. `feat: parse function call expressions`
3. `feat: parse full for do while and switch grammar`
4. `refactor: encapsulate LLVM module and builder in IRGenerator`
5. `feat: generate LLVM for function declarations and parameters`
6. `feat: generate LLVM for function calls and recursion`
7. `feat: add printf support`
8. `feat: generate LLVM for for and do while loops`
9. `feat: generate LLVM for switch statements`
10. `test: add codegen examples`
