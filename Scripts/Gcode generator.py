import xml.etree.ElementTree as ET

X_MIN = 0
Y_MIN = 0
X_MAX = 333
Y_MAX = 280
PEN_UP_HEIGHT = 2
PEN_UP_SPEED = 7800
MOVES_SPEED = 7800
UP = 'up'
DOWN = 'down'
GCODE_EXTENSION = '.gcode'
GCODE_EXTENSION_LEN = 6
MY_GCODE_FILE_NAME = 'PY_GCODE.gcode'
DEFAULT_GCODE_FILE_NAME = 'PY_GCODE_WARNING_WETEX_521521521.gcode'
START_MESSAGE_FOR_KLIPPER = f'G21\nG90\n'
FINAL_MESSAGE_FOR_KLIPPER = 'PRINT_END\n; EXECUTABLE_BLOCK_END'

def get_absolute_coords_from_inkml(inkml_path, only_coords=False, invert_y=True):
    tree = ET.parse(inkml_path)
    root = tree.getroot()
    moves = []
    
    # Пространство имен InkML (иногда может отсутствовать, тогда используйте './/trace')
    ns = {'ink': 'http://w3.org'}
    traces = root.findall('.//ink:trace', ns)
    
    if not traces:
        traces = root.findall('.//trace')
    
    for trace in traces:
            # Координаты разделены запятыми, X и Y — пробелами
            points = trace.text.strip().split(', ')

            if not only_coords:
                moves.append(DOWN)

            for p in points:
                p = list(map(int, p.split()))

                if invert_y:
                    p[1] = -p[1]

                moves.append(p)

            if not only_coords:
                moves.append(UP)
    
    return moves



def shift_coords_topright(points, X_MIN, Y_MAX):
    min_x = min(p[0] for p in points if isinstance(p, list))
    max_y = max(p[1] for p in points if isinstance(p, list))
    dx = X_MIN - min_x
    dy = Y_MAX - max_y
    return [[x + dx, y + dy] for x, y in points]

def get_difference_coords(sp, ep):
    '''Возвращает список из 2 элементов x и y, которые вычисляются как sp - ep\n
       Нужно для чтобы понимать, как переместиться в одну точку относительно другой'''
    x = sp[0] - ep[0]
    y = sp[1] - ep[1]

    return [x, y]

def format_list_into_gcode(raw, output_file=DEFAULT_GCODE_FILE_NAME):
    '''Перезаписывает файл .gcode\n
       Принимает список команд и относительных координат и путь до выходного файла (необязательно, есть значение по умолчанию)'''
    
    if len(output_file) <= GCODE_EXTENSION_LEN or output_file[-6:] != GCODE_EXTENSION:
        raise ValueError("Расширение файла для записи должно быть .gcode")

    x_check = X_MIN
    y_check = Y_MIN

    with open(output_file, mode='w') as file:
        file.write(START_MESSAGE_FOR_KLIPPER)
        for i in raw:
            if isinstance(i, list) and len(i) == 2:
                x_check = i[0]
                y_check = i[1]

                if not(X_MIN <= x_check <= X_MAX): # если X координата вышла за предел
                    raise Exception("Сопло может выйти за пределы X (слишком большая/маленькая координата X во входном списке)")
                
                if not(Y_MIN <= y_check <= Y_MAX): # если X координата вышла за предел
                    raise Exception("Сопло может выйти за пределы Y (слишком большая/маленькая координата Y во входном списке)")
                                

                file.write(f"G1 X{i[0]} Y{i[1]} F{MOVES_SPEED}\n")
            elif isinstance(i, str):
                if i == UP:
                    file.write(f"G1 Z{PEN_UP_HEIGHT} F{PEN_UP_SPEED}\n")
                elif i == DOWN:
                    file.write(f"G1 Z{-PEN_UP_HEIGHT} F{PEN_UP_SPEED}\n")

        file.write(FINAL_MESSAGE_FOR_KLIPPER)


# print(get_relative_coords_from_inkml("test2.inkml"))
print(get_absolute_coords_from_inkml("test2.inkml"))
print(shift_coords_topright(get_absolute_coords_from_inkml("test2.inkml", only_coords=True), X_MIN, Y_MAX))
# print(get_relative_coords_from_inkml("test2.inkml"))
format_list_into_gcode(shift_coords_topright(get_absolute_coords_from_inkml("test2.inkml", only_coords=True), X_MIN, Y_MAX), MY_GCODE_FILE_NAME)