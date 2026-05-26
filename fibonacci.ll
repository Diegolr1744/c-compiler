; ModuleID = "prog"
target triple = "arm64-apple-darwin25.3.0"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-n32:64-S128-Fn32"

define i32 @"fib"(i32 %"n")
{
entry:
  %"n.1" = alloca i32
  store i32 %"n", i32* %"n.1"
  %"n.2" = load i32, i32* %"n.1"
  %".4" = icmp sle i32 %"n.2", 1
  br i1 %".4", label %"if.then", label %"if.else"
if.then:
  %"n.3" = load i32, i32* %"n.1"
  ret i32 %"n.3"
if.else:
  %"n.4" = load i32, i32* %"n.1"
  %".7" = sub i32 %"n.4", 1
  %"fib.call" = call i32 @"fib"(i32 %".7")
  %"n.5" = load i32, i32* %"n.1"
  %".8" = sub i32 %"n.5", 2
  %"fib.call.1" = call i32 @"fib"(i32 %".8")
  %".9" = add i32 %"fib.call", %"fib.call.1"
  ret i32 %".9"
if.end:
  ret i32 0
}

define i32 @"main"()
{
entry:
  %"result" = alloca i32
  %"fib.call" = call i32 @"fib"(i32 5)
  store i32 %"fib.call", i32* %"result"
  %"result.1" = load i32, i32* %"result"
  %".3" = getelementptr inbounds [4 x i8], [4 x i8]* @".str.0", i32 0, i32 0
  %"printf.call" = call i32 (i8*, ...) @"printf"(i8* %".3", i32 %"result.1")
  %"result.2" = load i32, i32* %"result"
  ret i32 %"result.2"
}

declare i32 @"printf"(i8* %".1", ...)

@".str.0" = internal constant [4 x i8] c"%d\0a\00"
