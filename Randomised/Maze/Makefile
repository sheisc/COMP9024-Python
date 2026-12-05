####################################################################################
# 				How to Use (Python port)
#
# (1) Byte-compile the sources (syntax check)
#   make
# (2) Run the program
#   make run      (or: python3 main.py)
# (3) Extra programs
#   python3 counter_lock.py / python3 counter_no_lock.py / python3 access_image.py / python3 aslr.py
#   make game     (python3 MineSweeper.py, needs a display for turtle)
# (4) Clean the project
#   make clean
#
#                                                                 COMP9024
####################################################################################
TARGET_EXE = main
PY_SRC_FILES = $(shell find . -name "*.py")

all:
	python3 -m py_compile $(PY_SRC_FILES)

run:
	python3 main.py

game:
	python3 MineSweeper.py

clean:
	find . -name "__pycache__" | xargs rm -rf
	rm -f $(TARGET_EXE).gif
	find ./images -name "*.dot" | xargs rm -f

view:
	find ./images -name "*.png" | sort | xargs feh -g 720x540 &

normalize:
	find ./images -name "*.png" | xargs -I {} convert -resize 720x540\> -gravity center -background white {} {}

animation:
	convert -extent 720x540 -gravity center -background white -delay 30 -loop 0 images/*.png $(TARGET_EXE).gif
