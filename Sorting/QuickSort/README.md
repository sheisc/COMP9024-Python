> **Note:** This is a Python port of the C project [COMP9024/Sorting/QuickSort](https://github.com/sheisc/COMP9024/tree/main/Sorting/QuickSort). Run it with `python3 main.py` (or `make run`); `make` byte-compiles the sources and `make clean` removes generated files. The C-specific instructions below (gcc, `./main`, `src/*.c`) map to `main.py` and the snake_case Python modules next to it.

# QuickSort


### make view 

```sh
QuickSort$ make view

find ./images -name "*.png" | sort | xargs feh -g 1024x768  &
```

### The process of QuickSort(arr, 0, 5, 6)

```C
void QuickSort(ArrayElementTy *ptr, long left, long right, long n);
```

|Initial | 
|:-------------:|
| <img src="images/QuickSort_0000.png" width="80%" height="80%"> |

|QuickSort(arr, 0, 5, 6): partitionElement in the middle | 
|:-------------:|
| <img src="images/QuickSort_0001.png" width="80%" height="80%"> |

| partitionElement, {other elements} | partitionElement, [ < ],  [ >= ] | [ < ],  partitionElement, [ >= ] | 
|:-------------:|:-------------:|:-------------:|
|<img src="images/QuickSort_0002.png" width="100%" height="100%"> | <img src="images/QuickSort_0003.png" width="100%" height="100%"> | <img src="images/QuickSort_0004.png" width="100%" height="100%"> |


|QuickSort(arr, 2, 5, 6): partitionElement in the middle |
|:-------------:|
| <img src="images/QuickSort_0005.png" width="80%" height="80%"> |

| partitionElement, {other elements} | partitionElement, [ < ],  [ >= ] | [ < ],  partitionElement, [ >= ] | 
|:-------------:|:-------------:|:-------------:|
|<img src="images/QuickSort_0006.png" width="100%" height="100%"> | <img src="images/QuickSort_0007.png" width="100%" height="100%"> | <img src="images/QuickSort_0008.png" width="100%" height="100%"> |

|QuickSort(arr, 2, 3, 6): partitionElement in the middle |
|:-------------:|
| <img src="images/QuickSort_0009.png" width="80%" height="80%"> |

| partitionElement, {other elements} | partitionElement, [ < ],  [ >= ] | [ < ],  partitionElement, [ >= ] | 
|:-------------:|:-------------:|:-------------:|
|<img src="images/QuickSort_0010.png" width="100%" height="100%"> | <img src="images/QuickSort_0011.png" width="100%" height="100%"> | <img src="images/QuickSort_0012.png" width="100%" height="100%"> |

|Final | 
|:-------------:|
| <img src="images/QuickSort_0013.png" width="80%" height="80%"> |

### Output
```sh
QuickSort$ make
QuickSort$ ./main

Before sorting:
30 50 20 10 60 40 
After sorting:
10 20 30 40 50 60 
```