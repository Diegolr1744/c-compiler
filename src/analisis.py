# %%
import ply.lex as lex
import ply.yacc as yacc
from arbol import (
    Assignment,
    BinaryOp,
    Block,
    Declaration,
    Declarations,
    FunctionDeclaration,
    IfStatement,
    Literal,
    Parameter,
    Program,
    ReturnStatement,
    StatementList,
    UnaryOp,
    Variable,
    WhileStatement,
)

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

precedence = (
    ('nonassoc', 'IFX'),
    ('nonassoc', 'ELSE'),
    ('left', 'OR'),
    ('left', 'AND'),
    ('nonassoc', 'EQ', 'NEQ'),
    ('nonassoc', '<', '>', 'LEQ', 'GEQ'),
    ('left', '+', '-'),
    ('left', '*', '/', '%'),
    ('right', 'NOT', 'UMINUS'),
)

# %%
# ── Gramática ──────────────────────────────────────────────────────────────────

def p_Type(p):
    """
    Type : INT_KW
         | FLOAT_KW
         | VOID
    """
    p[0] = p[1]

def p_Program(p):
    """
    Program : FunctionDeclarations
    """
    functions = p[1]
    main = next((function for function in functions if function.name == 'main' and function.body is not None), None)
    p[0] = Program(
        main.body.decls if main else None,
        main.body.stmts if main else None,
        functions,
    )

def p_FunctionDeclarations(p):
    """
    FunctionDeclarations : FunctionDeclarations FunctionDeclaration
                         | FunctionDeclaration
    """
    if len(p) == 2:
        p[0] = [p[1]]
    else:
        p[1].append(p[2])
        p[0] = p[1]

def p_FunctionDeclaration(p):
    """
    FunctionDeclaration : Type ID '(' ParametersOpt ')' Block
                        | Type ID '(' ParametersOpt ')' ';'
    """
    body = p[6] if p[6] != ';' else None
    p[0] = FunctionDeclaration(p[2], p[1], p[4], body)

def p_ParametersOpt(p):
    """
    ParametersOpt : Parameters
                  | VOID
                  | empty
    """
    p[0] = p[1] if isinstance(p[1], list) else []

def p_Parameters(p):
    """
    Parameters : Parameters ',' Parameter
               | Parameter
    """
    if len(p) == 2:
        p[0] = [p[1]]
    else:
        p[1].append(p[3])
        p[0] = p[1]

def p_Parameter(p):
    """
    Parameter : Type ID
    """
    p[0] = Parameter(p[2], p[1])

def p_Block(p):
    """
    Block : '{' DeclarationsOpt StatementsOpt '}'
    """
    p[0] = Block(p[2], p[3])

def p_DeclarationsOpt(p):
    """
    DeclarationsOpt : Declarations
                    | empty
    """
    p[0] = p[1]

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
        p[0] = StatementList([p[1]])
    else:
        p[1].append(p[2])
        p[0] = p[1]

def p_StatementsOpt(p):
    """
    StatementsOpt : Statements
                  | empty
    """
    p[0] = p[1] if p[1] is not None else StatementList()

def p_Statement(p):
    """
    Statement : Assignment
              | IfStatement
              | WhileStatement
              | ForStatement
              | DoWhileStatement
              | ReturnStatement
              | Block
    """
    p[0] = p[1]

def p_IfStatement(p):
    """
    IfStatement : IF '(' Expression ')' Statement %prec IFX
                | IF '(' Expression ')' Statement ELSE Statement
    """
    p[0] = IfStatement(p[3], p[5], p[7] if len(p) == 8 else None)

def p_WhileStatement(p):
    """
    WhileStatement : WHILE '(' Expression ')' Statement
    """
    p[0] = WhileStatement(p[3], p[5])


def p_ForStatement(p):
    """
    ForStatement : FOR '(' ')' Statement
    """
    p[0] = p[4]


def p_DoWhileStatement(p):
    """
    DoWhileStatement : DO Statement WHILE '(' Expression ')' ';'
    """
    p[0] = p[2]

def p_ReturnStatement(p):
    """
    ReturnStatement : RETURN Expression ';'
                    | RETURN ';'
    """
    p[0] = ReturnStatement(p[2] if len(p) == 4 else None)

def p_Assignment(p):
    """
    Assignment : ID '=' Expression ';'
    """
    p[0] = Assignment(p[1], p[3])

def p_Expression_binary(p):
    """
    Expression : Expression '+' Expression
               | Expression '-' Expression
               | Expression '*' Expression
               | Expression '/' Expression
               | Expression '%' Expression
               | Expression EQ Expression
               | Expression NEQ Expression
               | Expression '<' Expression
               | Expression '>' Expression
               | Expression LEQ Expression
               | Expression GEQ Expression
               | Expression AND Expression
               | Expression OR Expression
    """
    p[0] = BinaryOp(p[2], p[1], p[3])

def p_Expression_unary(p):
    """
    Expression : NOT Expression
               | '-' Expression %prec UMINUS
    """
    p[0] = UnaryOp(p[1], p[2])

def p_Expression_group(p):
    '''
    Expression : '(' Expression ')'
    '''
    p[0] = p[2]

def p_Expression_literal(p):
    '''
    Expression : INTLIT
               | FLOATLIT
    '''
    if isinstance(p[1], float):
        p[0] = Literal(p[1], 'FLOAT')
    else:
        p[0] = Literal(p[1], 'INT')

def p_Expression_variable(p):
    '''
    Expression : ID
    '''
    p[0] = Variable(p[1])

def p_empty(p):
    """
    empty :
    """
    p[0] = None

def p_error(p):
    print("Syntax error in input!", p)

start = 'Program'

# %%
# ── Generación de código IR (llvmlite) ─────────────────────────────────────────
from arbol import Visitor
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

    def _is_bool(self, value):
        return isinstance(value.type, ir.IntType) and value.type.width == 1

    def _is_float(self, value):
        return value.type == floatType

    def _as_bool(self, value):
        if self._is_bool(value):
            return value
        if self._is_float(value):
            return builder.fcmp_ordered('!=', value, ir.Constant(floatType, 0.0))
        if isinstance(value.type, ir.IntType):
            return builder.icmp_signed('!=', value, ir.Constant(value.type, 0))
        raise TypeError(f"No se puede convertir {value.type} a booleano")

    def _coerce_numeric(self, lhs, rhs):
        if self._is_float(lhs) and not self._is_float(rhs):
            rhs = builder.sitofp(rhs, floatType)
        elif self._is_float(rhs) and not self._is_float(lhs):
            lhs = builder.sitofp(lhs, floatType)
        return lhs, rhs

    def visit_declarations(self, node: Declarations) -> None:
        if node.decls is not None:
            node.decls.accept(self)
        node.decl.accept(self)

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
        if node.functions:
            for function in node.functions:
                if function.name == 'main' and function.body is not None:
                    function.accept(self)
                    return
            return

        if node.decls is not None:
            node.decls.accept(self)
        if node.stmts is not None:
            node.stmts.accept(self)

    def visit_function_declaration(self, node: FunctionDeclaration) -> None:
        if node.name != 'main' or node.body is None:
            return

        node.body.accept(self)
        if not builder.block.is_terminated:
            builder.ret(ir.Constant(intType, 0))

    def visit_parameter(self, node: Parameter) -> None:
        pass

    def visit_statement_list(self, node: StatementList) -> None:
        for statement in node.statements:
            if builder.block.is_terminated:
                break
            statement.accept(self)

    def visit_block(self, node: Block) -> None:
        if node.decls is not None:
            node.decls.accept(self)
        node.stmts.accept(self)

    def visit_if_statement(self, node: IfStatement) -> None:
        node.condition.accept(self)
        condition = self._as_bool(self.stack.pop())

        current_function = builder.function
        then_block = current_function.append_basic_block('if.then')
        else_block = current_function.append_basic_block('if.else') if node.else_branch else None
        end_block = current_function.append_basic_block('if.end')

        builder.cbranch(condition, then_block, else_block or end_block)

        builder.position_at_end(then_block)
        node.then_branch.accept(self)
        if not builder.block.is_terminated:
            builder.branch(end_block)

        if node.else_branch:
            builder.position_at_end(else_block)
            node.else_branch.accept(self)
            if not builder.block.is_terminated:
                builder.branch(end_block)

        builder.position_at_end(end_block)

    def visit_while_statement(self, node: WhileStatement) -> None:
        current_function = builder.function
        condition_block = current_function.append_basic_block('while.cond')
        body_block = current_function.append_basic_block('while.body')
        end_block = current_function.append_basic_block('while.end')

        builder.branch(condition_block)

        builder.position_at_end(condition_block)
        node.condition.accept(self)
        condition = self._as_bool(self.stack.pop())
        builder.cbranch(condition, body_block, end_block)

        builder.position_at_end(body_block)
        node.body.accept(self)
        if not builder.block.is_terminated:
            builder.branch(condition_block)

        builder.position_at_end(end_block)

    def visit_assignment(self, node: Assignment) -> None:
        node.expression.accept(self)
        tmp = self.stack.pop()
        if node.variable not in self.symbol_table:
            raise KeyError(f"Variable '{node.variable}' no declarada")
        builder.store(tmp, self.symbol_table[node.variable])

    def visit_return_statement(self, node: ReturnStatement) -> None:
        if node.expression is None:
            builder.ret_void()
            return

        node.expression.accept(self)
        builder.ret(self.stack.pop())

    def visit_variable(self, node: Variable) -> None:
        if node.name not in self.symbol_table:
            raise KeyError(f"Variable '{node.name}' no declarada")
        self.stack.append(builder.load(self.symbol_table[node.name], name=node.name))

    def visit_unary_op(self, node: UnaryOp) -> None:
        node.operand.accept(self)
        operand = self.stack.pop()

        if node.op == '-':
            self.stack.append(builder.neg(operand))
        elif node.op == '!':
            condition = self._as_bool(operand)
            self.stack.append(builder.xor(condition, ir.Constant(condition.type, 1)))

    def visit_binary_op(self, node: BinaryOp) -> None:
        node.lhs.accept(self)
        node.rhs.accept(self)
        rhs = self.stack.pop()
        lhs = self.stack.pop()

        if node.op in ('&&', '||'):
            lhs = self._as_bool(lhs)
            rhs = self._as_bool(rhs)
            if node.op == '&&':
                self.stack.append(builder.and_(lhs, rhs))
            else:
                self.stack.append(builder.or_(lhs, rhs))
            return

        lhs, rhs = self._coerce_numeric(lhs, rhs)

        if node.op == '+':
            self.stack.append(builder.fadd(lhs, rhs) if self._is_float(lhs) else builder.add(lhs, rhs))
        elif node.op == '-':
            self.stack.append(builder.fsub(lhs, rhs) if self._is_float(lhs) else builder.sub(lhs, rhs))
        elif node.op == '*':
            self.stack.append(builder.fmul(lhs, rhs) if self._is_float(lhs) else builder.mul(lhs, rhs))
        elif node.op == '/':
            self.stack.append(builder.fdiv(lhs, rhs) if self._is_float(lhs) else builder.sdiv(lhs, rhs))
        elif node.op == '%':
            self.stack.append(builder.frem(lhs, rhs) if self._is_float(lhs) else builder.srem(lhs, rhs))
        elif node.op in ('==', '!=', '<', '>', '<=', '>='):
            if self._is_float(lhs):
                self.stack.append(builder.fcmp_ordered(node.op, lhs, rhs))
            else:
                self.stack.append(builder.icmp_signed(node.op, lhs, rhs))

# %%
# ── Prueba ─────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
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
