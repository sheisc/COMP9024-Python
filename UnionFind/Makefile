####################################################################################
#                               How to Use (Python port)
#
# (1) Byte-compile the sources (syntax check)
#   make
# (2) Run the program
#   make run      (or: python3 main.py)
# (3) View the generated images
#   make view
# (4) Clean the project
#   make clean
#                                                                 COMP9024
####################################################################################
PY_SRC_FILES = $(shell find . -name "*.py")

all:
	python3 -m py_compile $(PY_SRC_FILES)

run:
	python3 main.py

view:
	find ./images -name "*.png" | sort | xargs feh -g 1024x768  &

clean:
	find . -name "__pycache__" | xargs rm -rf
	find ./images -name "*.dot" | xargs rm -f
