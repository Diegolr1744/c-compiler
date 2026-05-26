# %%
import sys
import ply.lex as lex
import ply.yacc as yacc
from arbol import (
    Assignment,
    BinaryOp,
    Block,
    BreakStatement,
    CaseStatement,
    Declaration,
    Declarations,
    DefaultStatement,
    DoWhileStatement,
    ForStatement,
    FunctionCall,
    FunctionDeclaration,
    IfStatement,
    Literal,
    Parameter,
    Program,
    ReturnStatement,
    StatementList,
    SwitchStatement,
    UnaryOp,
    Variable,
    WhileStatement,
)

# ── Palabras reservadas ────────────────────────────────────────────────────────
reserved = {
    'if':     'IF',
    'else':   'ELSE',
    'while':  'WHILE',
    'for':    'FOR',
    'do':     'DO',
    'switch': 'SWITCH',
    'case':   'CASE',
    'default':'DEFAULT',
    'break':  'BREAK',
    'return': 'RETURN',
    'int':    'INT_KW',
    'float':  'FLOAT_KW',
    'void':   'VOID',
}

# ── Tokens ─────────────────────────────────────────────────────────────────────
tokens = (
    ['ID', 'INTLIT', 'FLOATLIT', 'STRINGLIT',
     'EQ', 'NEQ', 'LEQ', 'GEQ', 'AND', 'OR', 'NOT']
    + list(reserved.values())
)

t_ignore = ' \t'
literals = '+-*/%(){},;=<>:'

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

# ── Literales de cadena ───────────────────────────────────────────────────────
def t_STRINGLIT(t):
    r'\"([^\\\n]|(\\.))*?\"'
    t.value = bytes(t.value[1:-1], 'utf-8').decode('unicode_escape')
    return t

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
              | SwitchStatement
              | BreakStatement
              | ReturnStatement
              | FunctionCall ';'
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
    ForStatement : FOR '(' ForInitOpt ';' ExpressionOpt ';' ForUpdateOpt ')' Statement
    """
    p[0] = ForStatement(p[3], p[5], p[7], p[9])

def p_ForInitOpt(p):
    """
    ForInitOpt : AssignmentExpression
               | empty
    """
    p[0] = p[1]

def p_ForUpdateOpt(p):
    """
    ForUpdateOpt : AssignmentExpression
                 | empty
    """
    p[0] = p[1]

def p_ExpressionOpt(p):
    """
    ExpressionOpt : Expression
                  | empty
    """
    p[0] = p[1]

def p_DoWhileStatement(p):
    """
    DoWhileStatement : DO Statement WHILE '(' Expression ')' ';'
    """
    p[0] = DoWhileStatement(p[2], p[5])

def p_SwitchStatement(p):
    """
    SwitchStatement : SWITCH '(' Expression ')' '{' SwitchSectionsOpt '}'
    """
    p[0] = SwitchStatement(p[3], p[6])

def p_SwitchSectionsOpt(p):
    """
    SwitchSectionsOpt : SwitchSections
                      | empty
    """
    p[0] = p[1] if p[1] is not None else []

def p_SwitchSections(p):
    """
    SwitchSections : SwitchSections SwitchSection
                   | SwitchSection
    """
    if len(p) == 2:
        p[0] = [p[1]]
    else:
        p[1].append(p[2])
        p[0] = p[1]

def p_SwitchSection_case(p):
    """
    SwitchSection : CASE INTLIT ':' StatementsOpt
    """
    p[0] = CaseStatement(p[2], p[4])

def p_SwitchSection_default(p):
    """
    SwitchSection : DEFAULT ':' StatementsOpt
    """
    p[0] = DefaultStatement(p[3])

def p_BreakStatement(p):
    """
    BreakStatement : BREAK ';'
    """
    p[0] = BreakStatement()

def p_ReturnStatement(p):
    """
    ReturnStatement : RETURN Expression ';'
                    | RETURN ';'
    """
    p[0] = ReturnStatement(p[2] if len(p) == 4 else None)

def p_Assignment(p):
    """
    Assignment : AssignmentExpression ';'
    """
    p[0] = p[1]

def p_AssignmentExpression(p):
    """
    AssignmentExpression : ID '=' Expression
    """
    p[0] = Assignment(p[1], p[3])

def p_FunctionCall(p):
    """
    FunctionCall : ID '(' ArgumentsOpt ')'
    """
    p[0] = FunctionCall(p[1], p[3])

def p_ArgumentsOpt(p):
    """
    ArgumentsOpt : Arguments
                 | empty
    """
    p[0] = p[1] if p[1] is not None else []

def p_Arguments(p):
    """
    Arguments : Arguments ',' Expression
              | Expression
    """
    if len(p) == 2:
        p[0] = [p[1]]
    else:
        p[1].append(p[3])
        p[0] = p[1]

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

def p_Expression_function_call(p):
    '''
    Expression : FunctionCall
    '''
    p[0] = p[1]

def p_Expression_literal(p):
    '''
    Expression : INTLIT
               | FLOATLIT
               | STRINGLIT
    '''
    if isinstance(p[1], float):
        p[0] = Literal(p[1], 'FLOAT')
    elif isinstance(p[1], str):
        p[0] = Literal(p[1], 'STRING')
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
from llvmlite import ir, binding as llvm

intType = ir.IntType(32)
floatType = ir.DoubleType()
boolType = ir.IntType(1)
voidType = ir.VoidType()
i8Type = ir.IntType(8)

class IRGenerator(Visitor):
    def __init__(self):
        self.stack = []
        self.scopes = []
        self.functions = {}
        self.function_return_types = {}
        self.break_blocks = []
        self.string_counter = 0

        self.module = ir.Module(name="prog")
        
        llvm.initialize_native_target()
        llvm.initialize_native_asmprinter()

        target = llvm.Target.from_default_triple()
        target_machine = target.create_target_machine()

        self.module.triple = llvm.get_default_triple()
        self.module.data_layout = str(target_machine.target_data)
        self.builder = None
        self.current_function = None

    def generate(self, root: Program):
        root.accept(self)
        return self.module

    def _llvm_type(self, type_name):
        if type_name == 'int':
            return intType
        if type_name == 'float':
            return floatType
        if type_name == 'void':
            return voidType
        raise TypeError(f"Tipo no soportado: {type_name}")

    def _is_bool(self, value):
        return isinstance(value.type, ir.IntType) and value.type.width == 1

    def _is_float(self, value):
        return value.type == floatType

    def _as_bool(self, value):
        if self._is_bool(value):
            return value
        if self._is_float(value):
            return self.builder.fcmp_ordered('!=', value, ir.Constant(floatType, 0.0))
        if isinstance(value.type, ir.IntType):
            return self.builder.icmp_signed('!=', value, ir.Constant(value.type, 0))
        raise TypeError(f"No se puede convertir {value.type} a booleano")

    def _coerce_numeric(self, lhs, rhs):
        if self._is_bool(lhs):
            lhs = self.builder.zext(lhs, intType)
        if self._is_bool(rhs):
            rhs = self.builder.zext(rhs, intType)
        if self._is_float(lhs) and not self._is_float(rhs):
            rhs = self.builder.sitofp(rhs, floatType)
        elif self._is_float(rhs) and not self._is_float(lhs):
            lhs = self.builder.sitofp(lhs, floatType)
        return lhs, rhs

    def _coerce_to_type(self, value, target_type):
        if value.type == target_type:
            return value
        if target_type == floatType and isinstance(value.type, ir.IntType):
            return self.builder.sitofp(value, floatType)
        if target_type == intType and value.type == floatType:
            return self.builder.fptosi(value, intType)
        if target_type == intType and self._is_bool(value):
            return self.builder.zext(value, intType)
        if target_type == boolType:
            return self._as_bool(value)
        raise TypeError(f"No se puede convertir {value.type} a {target_type}")

    def _push_scope(self):
        self.scopes.append({})

    def _pop_scope(self):
        self.scopes.pop()

    def _declare_symbol(self, name, value):
        if not self.scopes:
            self._push_scope()
        self.scopes[-1][name] = value

    def _lookup_symbol(self, name):
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        raise KeyError(f"Variable '{name}' no declarada")

    def _declare_function_signature(self, node: FunctionDeclaration):
        if node.name in self.functions:
            return self.functions[node.name]

        return_type = self._llvm_type(node.return_type)
        param_types = [self._llvm_type(param.type) for param in node.parameters]
        fnty = ir.FunctionType(return_type, param_types)
        func = ir.Function(self.module, fnty, name=node.name)

        for arg, param in zip(func.args, node.parameters):
            arg.name = param.name

        self.functions[node.name] = func
        self.function_return_types[node.name] = node.return_type
        return func

    def visit_program(self, node: Program) -> None:
        for function in node.functions:
            self._declare_function_signature(function)

        for function in node.functions:
            if function.body is not None:
                function.accept(self)

    def visit_function_declaration(self, node: FunctionDeclaration) -> None:
        func = self.functions[node.name]
        if len(func.blocks) > 0:
            return

        old_builder = self.builder
        old_function = self.current_function
        old_scopes = self.scopes

        self.current_function = func
        entry = func.append_basic_block('entry')
        self.builder = ir.IRBuilder(entry)
        self.scopes = []
        self._push_scope()

        for arg, param in zip(func.args, node.parameters):
            ptr = self.builder.alloca(arg.type, name=param.name)
            self.builder.store(arg, ptr)
            self._declare_symbol(param.name, ptr)

        node.body.accept(self)

        if not self.builder.block.is_terminated:
            self._default_return(node.return_type)

        self.builder = old_builder
        self.current_function = old_function
        self.scopes = old_scopes

    def _default_return(self, return_type):
        if return_type == 'void':
            self.builder.ret_void()
        elif return_type == 'float':
            self.builder.ret(ir.Constant(floatType, 0.0))
        else:
            self.builder.ret(ir.Constant(intType, 0))

    def visit_parameter(self, node: Parameter) -> None:
        pass

    def visit_declarations(self, node: Declarations) -> None:
        if node.decls is not None:
            node.decls.accept(self)
        node.decl.accept(self)

    def visit_declaration(self, node: Declaration) -> None:
        ir_type = self._llvm_type(node.type)
        self._declare_symbol(node.variable, self.builder.alloca(ir_type, name=node.variable))

    def visit_statement_list(self, node: StatementList) -> None:
        for statement in node.statements:
            if self.builder.block.is_terminated:
                break
            stack_size = len(self.stack)
            statement.accept(self)
            if isinstance(statement, FunctionCall):
                while len(self.stack) > stack_size:
                    self.stack.pop()

    def visit_block(self, node: Block) -> None:
        self._push_scope()
        if node.decls is not None:
            node.decls.accept(self)
        node.stmts.accept(self)
        self._pop_scope()

    def visit_if_statement(self, node: IfStatement) -> None:
        node.condition.accept(self)
        condition = self._as_bool(self.stack.pop())

        then_block = self.current_function.append_basic_block('if.then')
        else_block = self.current_function.append_basic_block('if.else') if node.else_branch else None
        end_block = self.current_function.append_basic_block('if.end')

        self.builder.cbranch(condition, then_block, else_block or end_block)

        self.builder.position_at_end(then_block)
        node.then_branch.accept(self)
        if not self.builder.block.is_terminated:
            self.builder.branch(end_block)

        if node.else_branch:
            self.builder.position_at_end(else_block)
            node.else_branch.accept(self)
            if not self.builder.block.is_terminated:
                self.builder.branch(end_block)

        self.builder.position_at_end(end_block)

    def visit_while_statement(self, node: WhileStatement) -> None:
        condition_block = self.current_function.append_basic_block('while.cond')
        body_block = self.current_function.append_basic_block('while.body')
        end_block = self.current_function.append_basic_block('while.end')

        self.builder.branch(condition_block)

        self.builder.position_at_end(condition_block)
        node.condition.accept(self)
        condition = self._as_bool(self.stack.pop())
        self.builder.cbranch(condition, body_block, end_block)

        self.builder.position_at_end(body_block)
        self.break_blocks.append(end_block)
        node.body.accept(self)
        self.break_blocks.pop()
        if not self.builder.block.is_terminated:
            self.builder.branch(condition_block)

        self.builder.position_at_end(end_block)

    def visit_for_statement(self, node: ForStatement) -> None:
        if node.init is not None:
            node.init.accept(self)

        condition_block = self.current_function.append_basic_block('for.cond')
        body_block = self.current_function.append_basic_block('for.body')
        update_block = self.current_function.append_basic_block('for.update')
        end_block = self.current_function.append_basic_block('for.end')

        self.builder.branch(condition_block)

        self.builder.position_at_end(condition_block)
        if node.condition is not None:
            node.condition.accept(self)
            condition = self._as_bool(self.stack.pop())
        else:
            condition = ir.Constant(boolType, 1)
        self.builder.cbranch(condition, body_block, end_block)

        self.builder.position_at_end(body_block)
        self.break_blocks.append(end_block)
        node.body.accept(self)
        self.break_blocks.pop()
        if not self.builder.block.is_terminated:
            self.builder.branch(update_block)

        self.builder.position_at_end(update_block)
        if node.update is not None:
            node.update.accept(self)
        if not self.builder.block.is_terminated:
            self.builder.branch(condition_block)

        self.builder.position_at_end(end_block)

    def visit_do_while_statement(self, node: DoWhileStatement) -> None:
        body_block = self.current_function.append_basic_block('do.body')
        condition_block = self.current_function.append_basic_block('do.cond')
        end_block = self.current_function.append_basic_block('do.end')

        self.builder.branch(body_block)

        self.builder.position_at_end(body_block)
        self.break_blocks.append(end_block)
        node.body.accept(self)
        self.break_blocks.pop()
        if not self.builder.block.is_terminated:
            self.builder.branch(condition_block)

        self.builder.position_at_end(condition_block)
        node.condition.accept(self)
        condition = self._as_bool(self.stack.pop())
        self.builder.cbranch(condition, body_block, end_block)

        self.builder.position_at_end(end_block)

    def visit_switch_statement(self, node: SwitchStatement) -> None:
        node.expression.accept(self)
        value = self.stack.pop()
        if self._is_bool(value):
            value = self.builder.zext(value, intType)
        elif self._is_float(value):
            value = self.builder.fptosi(value, intType)

        case_nodes = [case for case in node.cases if isinstance(case, CaseStatement)]
        default_node = next((case for case in node.cases if isinstance(case, DefaultStatement)), None)

        end_block = self.current_function.append_basic_block('switch.end')
        default_block = self.current_function.append_basic_block('switch.default') if default_node else end_block
        case_blocks = [self.current_function.append_basic_block(f'switch.case.{case.value}') for case in case_nodes]

        switch_inst = self.builder.switch(value, default_block)
        for case_node, case_block in zip(case_nodes, case_blocks):
            switch_inst.add_case(ir.Constant(value.type, case_node.value), case_block)

        for index, (case_node, case_block) in enumerate(zip(case_nodes, case_blocks)):
            self.builder.position_at_end(case_block)
            self.break_blocks.append(end_block)
            case_node.body.accept(self)
            self.break_blocks.pop()

            if not self.builder.block.is_terminated:
                if index + 1 < len(case_blocks):
                    self.builder.branch(case_blocks[index + 1])
                elif default_node:
                    self.builder.branch(default_block)
                else:
                    self.builder.branch(end_block)

        if default_node:
            self.builder.position_at_end(default_block)
            self.break_blocks.append(end_block)
            default_node.body.accept(self)
            self.break_blocks.pop()
            if not self.builder.block.is_terminated:
                self.builder.branch(end_block)

        self.builder.position_at_end(end_block)

    def visit_case_statement(self, node: CaseStatement) -> None:
        node.body.accept(self)

    def visit_default_statement(self, node: DefaultStatement) -> None:
        node.body.accept(self)

    def visit_break_statement(self, node: BreakStatement) -> None:
        if not self.break_blocks:
            raise SyntaxError("break solo se puede usar dentro de un ciclo o switch")
        self.builder.branch(self.break_blocks[-1])

    def visit_assignment(self, node: Assignment) -> None:
        node.expression.accept(self)
        tmp = self.stack.pop()
        ptr = self._lookup_symbol(node.variable)
        tmp = self._coerce_to_type(tmp, ptr.type.pointee)
        self.builder.store(tmp, ptr)

    def visit_return_statement(self, node: ReturnStatement) -> None:
        return_type = self.current_function.function_type.return_type

        if node.expression is None:
            if return_type != voidType:
                raise TypeError("return vacío en función no void")
            self.builder.ret_void()
            return

        node.expression.accept(self)
        value = self.stack.pop()
        value = self._coerce_to_type(value, return_type)
        self.builder.ret(value)

    def visit_literal(self, node: Literal) -> None:
        if node.type == 'FLOAT':
            self.stack.append(ir.Constant(floatType, node.value))
        elif node.type == 'STRING':
            self.stack.append(self._global_string_ptr(node.value))
        else:
            self.stack.append(ir.Constant(intType, node.value))

    def visit_variable(self, node: Variable) -> None:
        ptr = self._lookup_symbol(node.name)
        self.stack.append(self.builder.load(ptr, name=node.name))

    def visit_unary_op(self, node: UnaryOp) -> None:
        node.operand.accept(self)
        operand = self.stack.pop()

        if node.op == '-':
            if self._is_float(operand):
                self.stack.append(self.builder.fneg(operand))
            else:
                self.stack.append(self.builder.neg(operand))
        elif node.op == '!':
            condition = self._as_bool(operand)
            self.stack.append(self.builder.xor(condition, ir.Constant(boolType, 1)))
        else:
            raise ValueError(f"Operador unario no soportado: {node.op}")

    def visit_binary_op(self, node: BinaryOp) -> None:
        node.lhs.accept(self)
        node.rhs.accept(self)
        rhs = self.stack.pop()
        lhs = self.stack.pop()

        if node.op in ('&&', '||'):
            lhs = self._as_bool(lhs)
            rhs = self._as_bool(rhs)
            if node.op == '&&':
                self.stack.append(self.builder.and_(lhs, rhs))
            else:
                self.stack.append(self.builder.or_(lhs, rhs))
            return

        lhs, rhs = self._coerce_numeric(lhs, rhs)

        if node.op == '+':
            self.stack.append(self.builder.fadd(lhs, rhs) if self._is_float(lhs) else self.builder.add(lhs, rhs))
        elif node.op == '-':
            self.stack.append(self.builder.fsub(lhs, rhs) if self._is_float(lhs) else self.builder.sub(lhs, rhs))
        elif node.op == '*':
            self.stack.append(self.builder.fmul(lhs, rhs) if self._is_float(lhs) else self.builder.mul(lhs, rhs))
        elif node.op == '/':
            self.stack.append(self.builder.fdiv(lhs, rhs) if self._is_float(lhs) else self.builder.sdiv(lhs, rhs))
        elif node.op == '%':
            self.stack.append(self.builder.frem(lhs, rhs) if self._is_float(lhs) else self.builder.srem(lhs, rhs))
        elif node.op in ('==', '!=', '<', '>', '<=', '>='):
            if self._is_float(lhs):
                self.stack.append(self.builder.fcmp_ordered(node.op, lhs, rhs))
            else:
                self.stack.append(self.builder.icmp_signed(node.op, lhs, rhs))
        else:
            raise ValueError(f"Operador binario no soportado: {node.op}")

    def visit_function_call(self, node: FunctionCall) -> None:
        if node.name in ('print', 'printf'):
            self.stack.append(self._emit_printf(node.arguments))
            return

        if node.name not in self.functions:
            raise KeyError(f"Función '{node.name}' no declarada")

        func = self.functions[node.name]
        if len(node.arguments) != len(func.args):
            raise TypeError(
                f"La función '{node.name}' esperaba {len(func.args)} argumentos "
                f"y recibió {len(node.arguments)}"
            )

        args = []
        for argument, parameter in zip(node.arguments, func.args):
            argument.accept(self)
            value = self.stack.pop()
            args.append(self._coerce_to_type(value, parameter.type))

        result = self.builder.call(func, args, name=f'{node.name}.call')
        if func.function_type.return_type != voidType:
            self.stack.append(result)

    def _declare_printf(self):
        if 'printf' in self.module.globals:
            return self.module.globals['printf']

        printf_type = ir.FunctionType(intType, [i8Type.as_pointer()], var_arg=True)
        return ir.Function(self.module, printf_type, name='printf')

    def _global_string_ptr(self, text):
        text_bytes = bytearray(text.encode('utf8')) + b'\00'
        string_type = ir.ArrayType(i8Type, len(text_bytes))
        name = f'.str.{self.string_counter}'
        self.string_counter += 1

        global_string = ir.GlobalVariable(self.module, string_type, name=name)
        global_string.linkage = 'internal'
        global_string.global_constant = True
        global_string.initializer = ir.Constant(string_type, text_bytes)

        zero = ir.Constant(intType, 0)
        return self.builder.gep(global_string, [zero, zero], inbounds=True)

    def _emit_printf(self, arguments):
        if len(arguments) == 0:
            raise TypeError("printf/print espera al menos 1 argumento")

        printf = self._declare_printf()

        # Forma compatible con C: printf("%d\n", valor);
        if isinstance(arguments[0], Literal) and arguments[0].type == 'STRING':
            fmt = self._global_string_ptr(arguments[0].value)
            compiled_args = [fmt]

            for argument in arguments[1:]:
                argument.accept(self)
                value = self.stack.pop()
                if self._is_bool(value):
                    value = self.builder.zext(value, intType)
                compiled_args.append(value)

            return self.builder.call(printf, compiled_args, name='printf.call')

        # Forma simple del mini-lenguaje: printf(valor); o print(valor);
        if len(arguments) != 1:
            raise TypeError("printf sin cadena de formato espera exactamente 1 argumento")

        arguments[0].accept(self)
        value = self.stack.pop()

        if self._is_bool(value):
            fmt = self._global_string_ptr("%d\n")
            value = self.builder.zext(value, intType)
        elif value.type == intType:
            fmt = self._global_string_ptr("%d\n")
        elif value.type == floatType:
            fmt = self._global_string_ptr("%f\n")
        else:
            raise TypeError(f"Tipo no soportado para printf: {value.type}")

        return self.builder.call(printf, [fmt, value], name='printf.call')

# %%
# ── Utilidades de compilación y prueba ─────────────────────────────────────────
def compile_source(data: str):
    lexer = lex.lex()
    parser = yacc.yacc(debug=False, write_tables=False)
    root = parser.parse(data, lexer=lexer)
    if root is None:
        raise SyntaxError("No se pudo construir el AST")

    irgen = IRGenerator()
    return irgen.generate(root)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        with open(sys.argv[1], 'r', encoding='utf-8') as file:
            data = file.read()
    else:
        data = """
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
        """

    module = compile_source(data)
    print(module)
