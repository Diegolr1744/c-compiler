# C Compiler Code Brewers

Compilador educativo para un subconjunto del lenguaje C, desarrollado en Python con **PLY** para el análisis léxico/sintáctico y **LLVMLite** para la generación de código intermedio en formato **LLVM IR**.

El proyecto implementa las etapas principales de un compilador:

1. Análisis léxico.
2. Análisis sintáctico.
3. Construcción del AST.
4. Generación de código intermedio LLVM IR.
5. Pruebas con programas de ejemplo.

---

## Objetivo del proyecto

El objetivo de este proyecto es construir un compilador para un subconjunto de C capaz de reconocer construcciones básicas del lenguaje y traducirlas a código intermedio LLVM IR.

El compilador soporta:

- Declaración de variables.
- Asignaciones.
- Literales enteros y flotantes.
- Operadores aritméticos.
- Operadores relacionales.
- Operadores lógicos.
- Conversión implícita de tipos.
- Estructuras de control:
  - `if`
  - `if / else`
  - `while`
  - `for`
  - `do / while`
  - `switch / case / default`
- Funciones con parámetros.
- Llamadas a funciones.
- Llamadas recursivas.
- `return`.
- `break`.
- Impresión mediante `printf`.
- Generación de código intermedio usando LLVMLite.

---

## Estructura del proyecto

```text
c-compiler/
│
├── README.md
├── requirements.txt
│
├── src/
│   ├── analisis.py
│   └── arbol.py
│
└── examples/
    ├── 01_if_else.mc
    ├── 02_while_for_do.mc
    ├── 03_switch.mc
    ├── 04_fibonacci.mc
    ├── 05_factorial.mc
    ├── 06_float_conversion.mc
    ├── 07_integrated_all.mc
    └── 08_printf_format.mc
```

---

## Descripción de carpetas y archivos

### `src/`

Contiene el código fuente principal del compilador.

#### `src/analisis.py`

Archivo principal del compilador.

Incluye:

- Definición del lexer con PLY.
- Definición de tokens.
- Definición de palabras reservadas.
- Reglas gramaticales del parser.
- Construcción de nodos AST.
- Generación de LLVM IR mediante LLVMLite.
- Clase `IRGenerator`.
- Función auxiliar para compilar código fuente.
- Punto de entrada para ejecutar archivos `.mc`.

Este archivo transforma un programa escrito en el subconjunto Mini-C a LLVM IR.

#### `src/arbol.py`

Contiene las clases del AST, es decir, la representación estructural del programa después del análisis sintáctico.

Incluye nodos como:

- `Program`
- `Declaration`
- `Declarations`
- `Assignment`
- `Literal`
- `Variable`
- `BinaryOp`
- `UnaryOp`
- `StatementList`
- `Block`
- `IfStatement`
- `WhileStatement`
- `ForStatement`
- `DoWhileStatement`
- `SwitchStatement`
- `CaseStatement`
- `DefaultStatement`
- `FunctionDeclaration`
- `FunctionCall`
- `ReturnStatement`
- `BreakStatement`

El AST permite separar el análisis sintáctico de la generación de código intermedio.

---

### `examples/`

Contiene programas de prueba escritos en el subconjunto Mini-C soportado por el compilador.

| Archivo | Propósito |
|---|---|
| `01_if_else.mc` | Prueba generación de branches con `if / else`. |
| `02_while_for_do.mc` | Prueba ciclos `while`, `for` y `do / while`. |
| `03_switch.mc` | Prueba `switch`, `case`, `default` y `break`. |
| `04_fibonacci.mc` | Prueba funciones recursivas con Fibonacci. |
| `05_factorial.mc` | Prueba funciones recursivas con factorial. |
| `06_float_conversion.mc` | Prueba soporte `float` y conversión implícita. |
| `07_integrated_all.mc` | Prueba integrada con varias construcciones. |
| `08_printf_format.mc` | Prueba impresión con `printf`. |

---

### `requirements.txt`

Contiene las dependencias necesarias para ejecutar el compilador.

```text
ply
llvmlite
```

---

## Requisitos

Para ejecutar el proyecto se necesita:

- Python 3.10 o superior.
- `pip`.
- Entorno virtual recomendado.
- Dependencias de `requirements.txt`.

Opcionalmente, para ejecutar directamente el LLVM IR generado, se puede instalar LLVM y usar el comando `lli`.

---

## Instalación

Desde la raíz del proyecto:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Verificar que las dependencias estén instaladas:

```bash
python -c "import ply; import llvmlite; print('PLY y LLVMLite instalados correctamente')"
```

---

## Cómo ejecutar el compilador

Para compilar un archivo de ejemplo y mostrar el LLVM IR generado en consola:

```bash
python3 src/analisis.py examples/04_fibonacci.mc
```

Para guardar la salida en un archivo `.ll`:

```bash
python3 src/analisis.py examples/04_fibonacci.mc > fibonacci.ll
```

---

## Ejecutar el LLVM IR con `lli`

Si tienes LLVM instalado y cuentas con el comando `lli`, puedes ejecutar el archivo `.ll` generado:

```bash
lli fibonacci.ll
```

Ejemplo esperado para Fibonacci de 5:

```text
5
```

Ejemplo para factorial de 5:

```bash
python3 src/analisis.py examples/05_factorial.mc > factorial.ll
lli factorial.ll
```

Salida esperada:

```text
120
```

Si no se tiene `lli`, aún se puede validar el proyecto revisando que el compilador genere LLVM IR correctamente sin errores.

---

## Probar todos los ejemplos

Para generar LLVM IR de todos los archivos dentro de `examples/`:

```bash
for f in examples/*.mc; do
  echo "================================"
  echo "Probando $f"
  python3 src/analisis.py "$f" > /tmp/out.ll
  echo "OK: generó LLVM IR"
done
```

---

## Funcionalidades soportadas

### Tipos de datos

```c
int
float
void
```

### Literales

```c
10
25
3.14
2.0
```

### Operadores aritméticos

```c
+
-
*
/
%
```

### Operadores relacionales

```c
==
!=
<
>
<=
>=
```

### Operadores lógicos

```c
&&
||
!
```

---

## Estructuras de control soportadas

### `if / else`

```c
int main() {
    int x;
    x = 5;

    if (x > 3) {
        x = 10;
    } else {
        x = 20;
    }

    printf(x);
    return x;
}
```

El generador produce bloques básicos para representar el flujo de control:

```text
if.then
if.else
if.end
```

---

### `while`

```c
int main() {
    int i;
    i = 0;

    while (i < 5) {
        i = i + 1;
    }

    return i;
}
```

El generador produce bloques como:

```text
while.cond
while.body
while.end
```

---

### `for`

```c
int main() {
    int i;
    int sum;

    sum = 0;

    for (i = 0; i < 5; i = i + 1) {
        sum = sum + i;
    }

    return sum;
}
```

El `for` se traduce a bloques para inicialización, condición, cuerpo, actualización y salida.

---

### `do / while`

```c
int main() {
    int i;
    i = 0;

    do {
        i = i + 1;
    } while (i < 5);

    return i;
}
```

A diferencia de `while`, el cuerpo de `do / while` se ejecuta al menos una vez antes de evaluar la condición.

---

### `switch / case / default`

```c
int main() {
    int x;
    int result;

    x = 2;
    result = 0;

    switch (x) {
        case 1:
            result = 10;
            break;
        case 2:
            result = 20;
            break;
        default:
            result = 30;
            break;
    }

    printf(result);
    return result;
}
```

El compilador soporta:

- `switch`
- `case`
- `default`
- `break`

---

## Funciones

El compilador soporta definición y llamado de funciones.

```c
int suma(int a, int b) {
    return a + b;
}

int main() {
    int result;
    result = suma(2, 3);
    printf(result);
    return result;
}
```

Durante la generación de LLVM IR, cada función se traduce a una función LLVM con su tipo de retorno y parámetros correspondientes.

Ejemplo esperado en LLVM IR:

```llvm
define i32 @"suma"(i32 %"a", i32 %"b")
```

---

## Parámetros de funciones

Los parámetros se reciben como argumentos LLVM y se almacenan en memoria local usando `alloca` y `store`, para poder tratarlos como variables normales dentro del cuerpo de la función.

Ejemplo conceptual:

```llvm
%"a.1" = alloca i32
store i32 %"a", i32* %"a.1"
```

---

## Funciones recursivas

El compilador soporta llamadas recursivas mediante generación en dos fases:

1. Primero se declaran las firmas de todas las funciones.
2. Después se generan los cuerpos de las funciones.

Este diseño permite que una función ya exista en la tabla de funciones cuando se compila su propio cuerpo.

---

### Fibonacci

```c
int fib(int n) {
    if (n <= 1) {
        return n;
    } else {
        return fib(n - 1) + fib(n - 2);
    }
}

int main() {
    int result;
    result = fib(5);
    printf(result);
    return result;
}
```

La salida LLVM IR debe contener:

```llvm
define i32 @"fib"(i32 %"n")
```

Y llamadas recursivas:

```llvm
call i32 @"fib"
```

---

### Factorial

```c
int fact(int n) {
    if (n <= 1) {
        return 1;
    } else {
        return n * fact(n - 1);
    }
}

int main() {
    int result;
    result = fact(5);
    printf(result);
    return result;
}
```

Salida esperada si se ejecuta con `lli`:

```text
120
```

---

## Soporte de `printf`

El compilador permite imprimir valores usando `printf`.

Forma simplificada:

```c
printf(x);
```

También se puede usar una cadena de formato explícita:

```c
printf("%d\n", x);
printf("%f\n", y);
```

Internamente, el compilador declara `printf` como una función externa de LLVM:

```llvm
declare i32 @"printf"(i8* %".1", ...)
```

Después genera una llamada a `printf` con el formato correspondiente.

Ejemplo de LLVM IR generado:

```llvm
%"printf.call" = call i32 (i8*, ...) @"printf"(i8* %".3", i32 %"result.1")
```

---

## Conversión implícita de tipos

El generador de código intermedio soporta conversiones implícitas cuando es necesario.

Ejemplo:

```c
float half(float x) {
    return x / 2.0;
}

int main() {
    float y;
    y = half(5);
    printf(y);
    return 0;
}
```

En este caso, el entero `5` puede convertirse implícitamente a `float` para coincidir con el tipo esperado por la función `half`.

Conversiones soportadas durante codegen:

- `int` a `float`
- `float` a `int` cuando el destino lo requiere
- `bool` a `int`
- valores numéricos a booleanos para condiciones

---

## Generación de LLVM IR

El archivo `src/analisis.py` genera LLVM IR usando LLVMLite.

Ejemplo de salida para Fibonacci:

```llvm
define i32 @"fib"(i32 %"n")
{
entry:
  %"n.1" = alloca i32
  store i32 %"n", i32* %"n.1"
  %"n.2" = load i32, i32* %"n.1"
  %".4" = icmp sle i32 %"n.2", 1
  br i1 %".4", label %"if.then", label %"if.else"
  ...
}
```

Esta salida demuestra:

- Creación de funciones LLVM.
- Manejo de parámetros.
- Uso de variables locales.
- Comparaciones.
- Branches condicionales.
- Llamadas recursivas.
- Declaración y uso de `printf`.

---

## Arquitectura general

```text
Código fuente Mini-C
        │
        ▼
Lexer PLY
        │
        ▼
Parser PLY
        │
        ▼
AST
        │
        ▼
IRGenerator
        │
        ▼
LLVM IR
```

---

## Etapas del compilador

### 1. Análisis léxico

El lexer identifica tokens como:

- Identificadores.
- Números enteros.
- Números flotantes.
- Strings.
- Palabras reservadas.
- Operadores.
- Símbolos del lenguaje.
- Comentarios.

### 2. Análisis sintáctico

El parser reconoce la estructura del programa:

- Declaraciones.
- Asignaciones.
- Expresiones.
- Bloques.
- Condicionales.
- Ciclos.
- Funciones.
- Switch.
- Return.
- Break.

### 3. AST

El AST representa el programa como una estructura de nodos.

Por ejemplo, un `if` se representa como un nodo con:

- Condición.
- Rama verdadera.
- Rama falsa opcional.

Una función se representa con:

- Nombre.
- Tipo de retorno.
- Parámetros.
- Cuerpo.

### 4. Generación de código intermedio

El `IRGenerator` recorre el AST y genera LLVM IR.

Maneja:

- Variables locales.
- Scopes.
- Operaciones aritméticas.
- Comparaciones.
- Operadores lógicos.
- Branches.
- Loops.
- Funciones.
- Llamadas.
- Recursividad.
- `printf`.

---

## Casos de prueba recomendados

Para validar el compilador se recomienda correr:

```bash
python3 src/analisis.py examples/01_if_else.mc
python3 src/analisis.py examples/02_while_for_do.mc
python3 src/analisis.py examples/03_switch.mc
python3 src/analisis.py examples/04_fibonacci.mc
python3 src/analisis.py examples/05_factorial.mc
python3 src/analisis.py examples/06_float_conversion.mc
python3 src/analisis.py examples/07_integrated_all.mc
python3 src/analisis.py examples/08_printf_format.mc
```

---

## Evidencia esperada

Al ejecutar:

```bash
python3 src/analisis.py examples/04_fibonacci.mc
```

La salida debe contener fragmentos como:

```llvm
define i32 @"fib"(i32 %"n")
```

```llvm
call i32 @"fib"
```

```llvm
declare i32 @"printf"
```

Esto confirma que el compilador genera funciones LLVM, llamadas recursivas y soporte de impresión.

---

## Commits principales sugeridos

Durante el desarrollo se recomienda mantener commits descriptivos:

```text
feat: add switch and control flow AST nodes
feat: complete LLVM codegen for functions loops switch and printf
test: add codegen examples for functions loops switch and printf
docs: add compiler architecture setup and examples
```

---

## Limitaciones conocidas

Este compilador es educativo y trabaja con un subconjunto de C, por lo que no cubre todo el estándar del lenguaje C.

Limitaciones actuales:

- No hay arreglos.
- No hay punteros.
- No hay estructuras `struct`.
- No hay manejo avanzado de memoria.
- No hay optimizaciones LLVM.
- El manejo de errores es básico.
- No se implementa una fase semántica completamente separada.
- La salida principal del compilador es LLVM IR textual.

---

## Autoría y contribuciones

El proyecto fue desarrollado de forma colaborativa, dividiendo responsabilidades por etapa del compilador.

| Rol | Responsabilidad |
|---|---|
| Kevin| Lexer, tokens, palabras reservadas, operadores, comentarios y soporte `float`. |
| Ezio  | Parser y gramática. |
| Diego | AST y nodos del árbol. |
| Sofia | Generación LLVM IR, branches, loops, funciones, recursividad y `printf`. |
| Sofia| Integración, ejemplos, README, reporte, debugging y documentación. |

---

## Conclusiones individuales 

Sofia Zugasti Delgado A00837478 

Durante el desarrollo de este proyecto pude comprender con mucha más profundidad cómo funciona la generación de código intermedio dentro de un compilador. Al inicio, una de las partes que más se me dificultó fue entender cómo pasar de una estructura abstracta como el AST a una representación más cercana a la ejecución, en este caso LLVM IR. Aunque ya tenía una idea general de que el parser construía una estructura del programa, no me quedaba completamente claro cómo esa información podía transformarse en instrucciones, bloques, funciones y saltos de control dentro de una representación intermedia.
Mi responsabilidad principal estuvo enfocada en la parte de LLVM/codegen, específicamente en el IRGenerator, la generación de branches, loops, funciones LLVM, llamadas a funciones, recursividad y soporte para printf. Esta fue una de las partes más retadoras porque no solo se trataba de traducir operaciones simples como sumas o asignaciones, sino de entender cómo representar el flujo real de un programa. Por ejemplo, para implementar un if/else fue necesario entender que LLVM no lo representa como una instrucción única, sino mediante bloques básicos como if.then, if.else e if.end, conectados con saltos condicionales. Lo mismo ocurrió con ciclos como while, for y do/while, donde fue necesario pensar en términos de bloques de condición, cuerpo, actualización y salida.
Otra parte que se me dificultó fue la generación de funciones reales en LLVM. Al principio, el código estaba muy centrado en una única función main, pero para soportar funciones con parámetros y llamadas recursivas fue necesario reorganizar la lógica del generador. Entendí que para permitir recursividad no basta con generar el cuerpo de una función directamente, sino que primero se deben declarar las firmas de todas las funciones y después generar sus cuerpos. Esto permite que una función como fib pueda llamarse a sí misma porque ya existe dentro del módulo LLVM antes de que se termine de compilar su cuerpo.
También aprendí la importancia de manejar correctamente los tipos y las conversiones implícitas. En un lenguaje como C, es común mezclar valores enteros y flotantes, pero en LLVM estas diferencias deben tratarse explícitamente. Esto me ayudó a comprender que el código intermedio es mucho más estricto que el código fuente, y que el compilador debe encargarse de transformar esas decisiones del lenguaje en instrucciones claras y válidas.
Este proyecto también me ayudó a conectar la idea de una representación intermedia con nuestro proyecto inicial de detección de plagio o clones de código. Antes veía la IR únicamente como una etapa interna de un compilador, pero ahora entiendo que puede ser una herramienta muy valiosa para analizar programas de una manera más profunda. A diferencia de una comparación basada solo en texto o tokens, una IR permite observar la estructura y el comportamiento del código de forma más normalizada. Esto significa que dos programas pueden verse diferentes a nivel superficial, pero generar una representación intermedia similar si realmente hacen lo mismo.`printf`.
