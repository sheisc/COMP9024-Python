####################################################################################
# 				How to Use (Python port)
#
# (1) Byte-compile (syntax check) the sources
#   make
# (2) Run the program
#   make run      (or: python3 main.py)
# (3) Clean the project
#   make clean
#
#                                                                 COMP9024
####################################################################################
PY_SRC_FILES = $(shell find . -name "*.py")

all:
	python3 -m py_compile $(PY_SRC_FILES)

run:
	python3 main.py

view:
	find . -name "*.png" -a -not -name "*NodeState.png" | sort | xargs feh -g 720x540 &

clean:
	find . -name "__pycache__" | xargs rm -rf
	find ./images -name "*.dot" | xargs rm -f
