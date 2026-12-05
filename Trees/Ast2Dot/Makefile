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
TARGET_EXE = main
PY_SRC_FILES = $(wildcard *.py)

all:
	python3 -m py_compile $(PY_SRC_FILES)

run:
	python3 main.py

view:
	find ./images -name "*.png" | sort | xargs feh -g 1024x768  &

normalize:
	find ./images -name "*.png" | xargs -I {} convert -resize 1024x768\> -gravity center -background white {} {}

animation:
	convert -extent 1024x768 -gravity center -background white -delay 50 -loop 0 images/*.png $(TARGET_EXE).gif

# clean all the files generated
clean:
	rm -rf __pycache__ $(TARGET_EXE).gif
	find ./images -name "*.dot" | xargs rm -f

.PHONY: all run view normalize animation clean
