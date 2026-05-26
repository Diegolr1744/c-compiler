from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Any

class ASTNode(ABC):
    @abstractmethod
    def accept(self, visitor: Visitor) -> None:
        pass

class Program(ASTNode):
    def __init__(self, decls: Any = None, stmts: Any = None, functions: Any = None) -> None:
        self.decls = decls
        self.stmts = stmts
        self.functions = functions or []

    def accept(self, visitor: Visitor):
        visitor.visit_program(self)

class Declaration(ASTNode):
    def __init__(self, variable: Any, type: Any) -> None:
        self.variable = variable
        self.type = type

    def accept(self, visitor: Visitor):
        visitor.visit_declaration(self)

class Declarations(ASTNode):
    def __init__(self, decls: Declarations, decl: Declaration) -> None:
        self.decls = decls
        self.decl = decl

    def accept(self, visitor: Visitor):
        visitor.visit_declarations(self)

class Assignment(ASTNode):
    def __init__(self, variable: Any, expression: ASTNode) -> None:
        self.variable = variable
        self.expression = expression

    def accept(self, visitor: Visitor):
        visitor.visit_assignment(self)

class StatementList(ASTNode):
    def __init__(self, statements: list[ASTNode] | None = None) -> None:
        self.statements = statements or []

    def append(self, statement: ASTNode) -> None:
        self.statements.append(statement)

    def accept(self, visitor: Visitor):
        visitor.visit_statement_list(self)

class Block(ASTNode):
    def __init__(self, decls: Any = None, stmts: StatementList | None = None) -> None:
        self.decls = decls
        self.stmts = stmts or StatementList()

    def accept(self, visitor: Visitor):
        visitor.visit_block(self)

class IfStatement(ASTNode):
    def __init__(self, condition: ASTNode, then_branch: ASTNode, else_branch: ASTNode | None = None) -> None:
        self.condition = condition
        self.then_branch = then_branch
        self.else_branch = else_branch

    def accept(self, visitor: Visitor):
        visitor.visit_if_statement(self)

class WhileStatement(ASTNode):
    def __init__(self, condition: ASTNode, body: ASTNode) -> None:
        self.condition = condition
        self.body = body

    def accept(self, visitor: Visitor):
        visitor.visit_while_statement(self)

class ForStatement(ASTNode):
    def __init__(
        self,
        init: ASTNode | None,
        condition: ASTNode | None,
        update: ASTNode | None,
        body: ASTNode
    ) -> None:
        self.init = init
        self.condition = condition
        self.update = update
        self.body = body

    def accept(self, visitor: Visitor):
        visitor.visit_for_statement(self)

class DoWhileStatement(ASTNode):
    def __init__(self, body: ASTNode, condition: ASTNode) -> None:
        self.body = body
        self.condition = condition

    def accept(self, visitor: Visitor):
        visitor.visit_do_while_statement(self)

class SwitchStatement(ASTNode):
    def __init__(self, expression: ASTNode, cases: list[ASTNode] | None = None) -> None:
        self.expression = expression
        self.cases = cases or []

    def accept(self, visitor: Visitor):
        visitor.visit_switch_statement(self)

class CaseStatement(ASTNode):
    def __init__(self, value: Any, body: StatementList | None = None) -> None:
        self.value = value
        self.body = body or StatementList()

    def accept(self, visitor: Visitor):
        visitor.visit_case_statement(self)

class DefaultStatement(ASTNode):
    def __init__(self, body: StatementList | None = None) -> None:
        self.body = body or StatementList()

    def accept(self, visitor: Visitor):
        visitor.visit_default_statement(self)

class Parameter(ASTNode):
    def __init__(self, name: Any, type: Any) -> None:
        self.name = name
        self.type = type

    def accept(self, visitor: Visitor):
        visitor.visit_parameter(self)

class FunctionDeclaration(ASTNode):
    def __init__(self, name: Any, return_type: Any, parameters: list[Parameter] | None = None, body: Block | None = None) -> None:
        self.name = name
        self.return_type = return_type
        self.parameters = parameters or []
        self.body = body

    def accept(self, visitor: Visitor):
        visitor.visit_function_declaration(self)

class FunctionCall(ASTNode):
    def __init__(self, name: str, arguments: list[ASTNode] | None = None) -> None:
        self.name = name
        self.arguments = arguments or []

    def accept(self, visitor: Visitor):
        visitor.visit_function_call(self)

class BreakStatement(ASTNode):
    def accept(self, visitor: Visitor):
        visitor.visit_break_statement(self)

class ReturnStatement(ASTNode):
    def __init__(self, expression: ASTNode | None = None) -> None:
        self.expression = expression

    def accept(self, visitor: Visitor):
        visitor.visit_return_statement(self)

class Literal(ASTNode):
    def __init__(self, value: Any, type: str) -> None:
        self.value = value
        self.type = type

    def accept(self, visitor: Visitor):
        visitor.visit_literal(self)

    def __str__(self):
        return f"[LIT, {self.value}]"

class Variable(ASTNode):
    def __init__(self, name: Any, type: str | None = None) -> None:
        self.name = name
        self.type = type

    def accept(self, visitor: Visitor):
        visitor.visit_variable(self)

    def __str__(self):
        return f"[VAR, {self.name}]"

class BinaryOp(ASTNode):
    def __init__(self, op: str, lhs: ASTNode, rhs: ASTNode) -> None:
        self.lhs = lhs
        self.rhs = rhs
        self.op = op

    def accept(self, visitor: Visitor):
        visitor.visit_binary_op(self)

    def __str__(self):
        return f"[{self.op}, {self.lhs}, {self.rhs}]"

class UnaryOp(ASTNode):
    def __init__(self, op: str, operand: ASTNode) -> None:
        self.op = op
        self.operand = operand

    def accept(self, visitor: Visitor):
        visitor.visit_unary_op(self)

    def __str__(self):
        return f"[{self.op}, {self.operand}]"

class Visitor(ABC):
    @abstractmethod
    def visit_literal(self, node: Literal) -> None:
        pass

    @abstractmethod
    def visit_variable(self, node: Variable) -> None:
        pass

    @abstractmethod
    def visit_binary_op(self, node: BinaryOp) -> None:
        pass

    def visit_statement_list(self, node: StatementList) -> None:
        raise NotImplementedError("statement list visitor not implemented")

    def visit_block(self, node: Block) -> None:
        raise NotImplementedError("block visitor not implemented")

    def visit_if_statement(self, node: IfStatement) -> None:
        raise NotImplementedError("if statement visitor not implemented")

    def visit_while_statement(self, node: WhileStatement) -> None:
        raise NotImplementedError("while statement visitor not implemented")

    def visit_for_statement(self, node: ForStatement) -> None:
        raise NotImplementedError("for statement visitor not implemented")

    def visit_do_while_statement(self, node: DoWhileStatement) -> None:
        raise NotImplementedError("do while visitor not implemented")

    def visit_switch_statement(self, node: SwitchStatement) -> None:
        raise NotImplementedError("switch visitor not implemented")

    def visit_case_statement(self, node: CaseStatement) -> None:
        raise NotImplementedError("case visitor not implemented")

    def visit_default_statement(self, node: DefaultStatement) -> None:
        raise NotImplementedError("default visitor not implemented")

    def visit_parameter(self, node: Parameter) -> None:
        raise NotImplementedError("parameter visitor not implemented")

    def visit_function_declaration(self, node: FunctionDeclaration) -> None:
        raise NotImplementedError("function declaration visitor not implemented")

    def visit_function_call(self, node: FunctionCall) -> None:
        raise NotImplementedError("function call visitor not implemented")

    def visit_break_statement(self, node: BreakStatement) -> None:
        raise NotImplementedError("break statement visitor not implemented")

    def visit_return_statement(self, node: ReturnStatement) -> None:
        raise NotImplementedError("return statement visitor not implemented")

    def visit_unary_op(self, node: UnaryOp) -> None:
        raise NotImplementedError("unary operator visitor not implemented")

class Calculator(Visitor):
    def __init__(self):
        self.stack = []

    def visit_literal(self, node: Literal) -> None:
        self.stack.append(node.value)

    def visit_variable(self, node: Variable) -> None:
        pass

    def visit_binary_op(self, node: BinaryOp) -> None:
        node.lhs.accept(self)
        node.rhs.accept(self)
        rhs = self.stack.pop()
        lhs = self.stack.pop()
        if node.op == '+':
            self.stack.append(lhs + rhs)
        elif node.op == '-':
            self.stack.append(lhs - rhs)
        elif node.op == '*':
            self.stack.append(lhs * rhs)
        elif node.op == '/':
            self.stack.append(lhs / rhs)
        elif node.op == '%':
            self.stack.append(lhs % rhs)

    def visit_unary_op(self, node: UnaryOp) -> None:
        node.operand.accept(self)
        operand = self.stack.pop()
        if node.op == '-':
            self.stack.append(-operand)
        elif node.op == '!':
            self.stack.append(not operand)
