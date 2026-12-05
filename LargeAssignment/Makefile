####################################################################################
# Python port of SCC.  How to use:
#
# 1. Test all testcases in tests
#
#   make
#   make compileAll
#   make runAll
#
# 2. Test one testcase
#
#   make
#   make compileOne SCC_SRC_FILE=tests/Factorial.scc
#   make runOne SCC_SRC_FILE=tests/Factorial.scc
#
# The runtime library in libs/ (SccHeap.c, SccLib.c) is still written in C,
# because it is linked (by gcc) into the programs compiled by scc.
####################################################################################


PROJ_ROOT_PATH = $(shell pwd)

PY_SRC_FILES = scc.py lex.py expr.py stmt.py decl.py func.py emit.py error.py

SCC = python3 scc.py

#ALL_SCC_SRC_FILES = ./tests/Factorial.scc ./tests/Stack.scc ./tests/BinaryTree.scc ./tests/EnvVars.scc ./tests/MultipleArguments.scc ./tests/DoWhile.scc ./tests/Associativity.scc ./tests/SystemPython3.scc
ALL_SCC_SRC_FILES = ./tests/Factorial.scc ./tests/Stack.scc ./tests/BinaryTree.scc ./tests/EnvVars.scc ./tests/MultipleArguments.scc ./tests/Associativity.scc ./tests/SystemPython3.scc


SCC_SRC_FILE = tests/Factorial.scc

CC          = gcc -g

all:
	python3 -m py_compile $(PY_SRC_FILES)

run:
	$(SCC) < ${SCC_SRC_FILE}

compileOne:
	$(SCC) < ${SCC_SRC_FILE} > ${SCC_SRC_FILE}.s
	@echo "\n\n   x86_64 assembly code generated in ${SCC_SRC_FILE}.s\n\n"

runOne:
	$(SCC) < ${SCC_SRC_FILE} > ${SCC_SRC_FILE}.s
	$(CC) -no-pie ${SCC_SRC_FILE}.s libs/SccHeap.c libs/SccLib.c -I ${PROJ_ROOT_PATH}/libs -o ${SCC_SRC_FILE}.exe
	${SCC_SRC_FILE}.exe


compileAll:
	@for testCase in ${ALL_SCC_SRC_FILES}; do \
		echo "\n\n...... $$testCase .... \n\n"; \
		$(SCC) < $$testCase > $$testCase.s; \
		echo "   x86_64 assembly code generated in $$testCase.s\n"; \
	done

runAll:
	@for testCase in ${ALL_SCC_SRC_FILES}; do \
		echo "\n\n...... $$testCase .... \n\n"; \
		$(SCC) < $$testCase > $$testCase.s; \
		$(CC) -no-pie $$testCase.s libs/SccHeap.c libs/SccLib.c -I ${PROJ_ROOT_PATH}/libs -o $$testCase.exe; \
		$$testCase.exe; \
	done

# https://gcc.gnu.org/onlinedocs/gcc-4.9.2/gcc/Preprocessor-Options.html
testHeap:
	$(CC) -D USE_OUR_MALLOC_FREE libs/TestSccHeap.c libs/SccHeap.c -I ${PROJ_ROOT_PATH}/libs -o TestSccHeap
	./TestSccHeap

clean:
	rm -rf __pycache__ *.o *.scc.s TestSccHeap
	make -C tests
