####################################################################################
# 				How to Use
#
# (1) Check the Python sources (byte-compile them)
#   make
# (2) Run the program
#   make run        (or: python3 main.py)
# (3) Clean the project
#   make clean
#
#                                                                 COMP9024
####################################################################################
PY_SRC_FILES = $(wildcard *.py)

# the default target
all:
	python3 -m py_compile $(PY_SRC_FILES)

run:
	python3 main.py

view:
	find ./images -name "*.png" | sort | xargs feh -g 1024x768  &

# clean all the files generated
clean:
	rm -rf __pycache__
	find ./images -name "*.dot" | xargs rm -f
