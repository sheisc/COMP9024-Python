####################################################################################
# 				How to Use
#
# (1) Check the project (byte-compile the Python sources)
#   make
# (2) Run the program
#   make run      (or: python3 main.py)
# (3) Clean the project
#   make clean
#
#                                                                 COMP9024
####################################################################################
PY_SRC_FILES = $(wildcard *.py)

all:
	python3 -m py_compile $(PY_SRC_FILES)

run:
	python3 main.py

view:
	find . -name "*.png" -a -not -name  "*NodeState.png" | sort | xargs feh -g 720x540 &

# clean all the files generated
clean:
	rm -rf __pycache__
	find ./images -name "*.dot" | xargs rm -f

.PHONY: all run view clean
