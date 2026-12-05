####################################################################################
# 				How to Use (Python port)
#
# (1) Check the project (byte-compile all *.py files)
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

clean:
	find . -name "__pycache__" | xargs rm -rf

view:
	find ./images -name "*.png" | sort | xargs feh -F  &
