# %%
import ply.lex as lex
import ply.yacc as yacc
from arbol import Literal, BinaryOp, Program, Assignment, Declaration, Declarations

# ── Palabras reservadas ────────────────────────────────────────────────────────
reserved = {
    'if':    'IF',
    'else':  'ELSE',
    'while': 'WHILE',
    'for':   'FOR',
    'do':    'DO',
    'return':'RETURN',
    'int':   'INT_KW',
    'float': 'FLOAT_KW',
    'void':  'VOID',
}

# ── Tokens ─────────────────────────────────────────────────────────────────────
tokens = (
    ['ID', 'INTLIT', 'FLOATLIT',
     'EQ', 'NEQ', 'LEQ', 'GEQ', 'AND', 'OR', 'NOT']
    + list(reserved.values())
)

t_ignore  = ' \t'
literals  = '+-*/%(){},;=<>'

# ── Operadores de comparación (funciones primero para mayor prioridad) ─────────
def t_EQ(t):
    r'=='
    return t

def t_NEQ(t):
    r'!='
    return t

def t_LEQ(t):
    r'<='
    return t

def t_GEQ(t):
    r'>='
    return t

def t_AND(t):
    r'&&'
    return t

def t_OR(t):
    r'\|\|'
    return t

def t_NOT(t):
    r'!'
    return t

# ── Comentarios (ignorados) ────────────────────────────────────────────────────
def t_COMMENT_MULTI(t):
    r'/\*(.|\n)*?\*/'
    t.lexer.lineno += t.value.count('\n')
    # no return → se descarta

def t_COMMENT_SINGLE(t):
    r'//.*'
    pass  # ignorar hasta fin de línea

# ── Literales numéricos (FLOATLIT ANTES de INTLIT) ────────────────────────────
def t_FLOATLIT(t):
    r'[0-9]+\.[0-9]+'
    t.value = float(t.value)
    return t

def t_INTLIT(t):
    r'[0-9]+'
    t.value = int(t.value)
    return t

# ── Identificadores y palabras reservadas ─────────────────────────────────────
def t_ID(t):
    r'[a-zA-Z_][a-zA-Z_0-9]*'
    t.type = reserved.get(t.value, 'ID')
    return t

# ── Saltos de línea ────────────────────────────────────────────────────────────
def t_newline(t):
    r'\n+'
    t.lexer.lineno += len(t.value)

def t_error(t):
    print(f"Illegal character '{t.value[0]}'")
    t.lexer.skip(1)

# %%
# ── Gramática ──────────────────────────────────────────────────────────────────

def p_Type(p):
    """
    Type : INT_KW
         | FLOAT_KW
         | VOID
         | ID
    """
    p[0] = p[1]

def p_Program(p):
    """
    Program : Type ID '(' ')' '{' Declarations Statements '}'
    """
    p[0] = Program(p[6], p[7])

def p_Declarations(p):
    """
    Declarations : Declarations Declaration
                 | Declaration
    """
    if len(p) == 2:
        p[0] = Declarations(None, p[1])
    else:
        p[0] = Declarations(p[1], p[2])

def p_Declaration(p):
    """
    Declaration : Type ID ';'
    """
    p[0] = Declaration(p[2], p[1])

def p_Statements(p):
    """
    Statements : Statements Statement
               | Statement
    """
    if len(p) == 2:
        p[0] = p[1]
    else:
        raise NotImplementedError("Multiple statements not yet supported")

def p_Statement(p):
    """
    Statement : Assignment
    """
    p[0] = p[1]

def p_Assignment(p):
    """
    Assignment : ID '=' Expression ';'
    """
    p[0] = Assignment(p[1], p[3])

def p_Expression(p):
    """
    Expression : Expression '+' Term
               | Term
    """
    if len(p) == 2:
        p[0] = p[1]
    else:
        p[0] = BinaryOp('+', p[1], p[3])

def p_Term(p):
    """
    Term : Term '*' Factor
         | Factor
    """
    if len(p) == 2:
        p[0] = p[1]
    else:
        p[0] = BinaryOp('*', p[1], p[3])

def p_Factor(p):
    '''
    Factor : INTLIT
           | FLOATLIT
           | '(' Expression ')'
    '''
    if len(p) == 2:
        if isinstance(p[1], float):
            p[0] = Literal(p[1], 'FLOAT')
        else:
            p[0] = Literal(p[1], 'INT')
    else:
        p[0] = p[2]

def p_error(p):
    print("Syntax error in input!", p)

start = 'Program'

# %%
# ── Generación de código IR (llvmlite) ─────────────────────────────────────────
from arbol import Visitor, Variable
from llvmlite import ir

intType   = ir.IntType(32)
floatType = ir.DoubleType()          # <-- soporte float

module = ir.Module(name="prog")

# int main() {
fnty  = ir.FunctionType(intType, [])
func  = ir.Function(module, fnty, name='main')
entry = func.append_basic_block('entry')
builder = ir.IRBuilder(entry)

class IRGenerator(Visitor):
    def __init__(self):
        self.stack = []
        self.symbol_table = {}

    def visit_declarations(self, node: Declarations) -> None:
        node.decl.accept(self)
        if node.decls is not None:
            node.decls.accept(self)

    def visit_declaration(self, node: Declaration) -> None:
        # Elegir el tipo IR según el tipo declarado
        if node.type == 'float':
            ir_type = floatType
        else:
            ir_type = intType
        self.symbol_table[node.variable] = builder.alloca(ir_type, name=node.variable)

    def visit_literal(self, node: Literal) -> None:
        if node.type == 'FLOAT':
            self.stack.append(floatType(node.value))
        else:
            self.stack.append(intType(node.value))

    def visit_program(self, node: Program) -> None:
        node.decls.accept(self)
        node.stmts.accept(self)

    def visit_assignment(self, node: Assignment) -> None:
        node.expression.accept(self)
        tmp = self.stack.pop()
        if node.variable not in self.symbol_table:
            raise KeyError(f"Variable '{node.variable}' no declarada")
        builder.store(tmp, self.symbol_table[node.variable])

    def visit_variable(self, node: Variable) -> None:
        pass

    def visit_binary_op(self, node: BinaryOp) -> None:
        node.lhs.accept(self)
        node.rhs.accept(self)
        rhs = self.stack.pop()
        lhs = self.stack.pop()

        if node.op == '+':
            self.stack.append(builder.add(lhs, rhs))
        elif node.op == '*':
            self.stack.append(builder.mul(lhs, rhs))

# %%
# ── Prueba ─────────────────────────────────────────────────────────────────────
data = """
int main()
{
    int f;
    int i;

    f = 10;
}
"""

lexer  = lex.lex()
parser = yacc.yacc(debug=False, write_tables=False)
root   = parser.parse(data)

print(root)
irgen = IRGenerator()
root.accept(irgen)

print(module)

# %%
irgen.stack
# %%