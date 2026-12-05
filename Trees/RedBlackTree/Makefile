####################################################################################
# 				How to Use (Python port)
#
# (1) Check the sources (byte-compile)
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
	find ./images -name "*.png" | sort | xargs feh --scale-down -g 1024x768  &

normalize:
	find ./images -name "*.png" | xargs -I {} convert -resize 1024x768\> -gravity center -background white {} {}

animation:
	convert -extent 1024x768 -gravity center -background white -delay 200 -loop 0 images/*.png main.gif

clean:
	rm -rf __pycache__ main.gif
	find ./images -name "*.dot" | xargs rm -f
