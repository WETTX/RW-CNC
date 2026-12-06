import xml.etree.ElementTree as ET

UP = 'up'
DOWN = 'down'
UP_HEIGHT = 2
GCODE_EXTENSION = '.gcode'
GCODE_EXTENSION_LEN = 6
GCODE_FILE_NAME = 'PY_GCODE.gcode'
FINAL_MESSAGE_FOR_KLIPPER = 'PRINT_END\n; EXECUTABLE_BLOCK_END\n'

def get_difference_coords(sp, ep):
    '''Возвращает список из 2 элементов x и y, которые вычисляются как sp - ep\n
       Нужно для чтобы понимать, как переместиться в следующую точку относительно последней'''

    sp_int = list(map(int, sp.split()))
    ep_int = list(map(int, ep.split()))

    x = sp_int[0] - ep_int[0]
    y = sp_int[1] - ep_int[1]

    return [x, y]

def get_relative_coords_by_inkml(inkml_path):
    '''Возвращает готовый список относительных координат перемещения пера, не зависит от стартовой точки\n
       Берет данные из .inkml файла, ничего кроме координат не должно быть в trace (нажим на перо например)'''

    tree = ET.parse(inkml_path)
    root = tree.getroot()
    gcode_moves = []

    # Пространство имен InkML (иногда может отсутствовать, тогда используйте './/trace')
    ns = {'ink': 'http://w3.org'}
    traces = root.findall('.//ink:trace', ns)

    if not traces:
        traces = root.findall('.//trace')

    for trace in traces:
            # Координаты разделены запятыми, X и Y — пробелами
            points = trace.text.strip().split(', ')
            x_coords = []
            y_coords = []
            # print(points)
             
            last_p = points[0]
            gcode_moves.append(DOWN)
            for p in points[1:]:
                gcode_moves.append(get_difference_coords(p, last_p))
                # print(difference_between_points_xy(p, last_p))

                last_p = p
            gcode_moves.append(UP)

    return gcode_moves

def format_list_into_gcode(raw, output_file='PY_GCODE_WARNING_WETEX_521521521.gcode'):
    '''Перезаписывает файл (PY_GCODE.gcode по умолчанию)\n
       Принимает список команд и относительных координат и путь до выходного файла'''
    
    if len(output_file) <= GCODE_EXTENSION_LEN or output_file[-6:] != GCODE_EXTENSION:
        raise ValueError("Расширение файла для записи должно быть .gcode")

    with open(output_file, mode='w') as file:
        file.write(f"G21\nG91\n")
        for i in raw:
            if isinstance(i, list) and len(i) == 2:
                file.write(f"G1 X{i[0]} Y{i[1]} F7800\n")
            elif isinstance(i, str):
                if i == UP:
                    file.write(f"G1 Z{UP_HEIGHT} F7800\n")
                elif i == DOWN:
                    file.write(f"G1 Z{-UP_HEIGHT} F7800\n")

        file.write(FINAL_MESSAGE_FOR_KLIPPER)



format_list_into_gcode(get_relative_coords_by_inkml("test2.inkml"), GCODE_FILE_NAME)
# print(get_relative_coords_by_inkml("test2.inkml"))