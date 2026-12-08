import xml.etree.ElementTree as ET
import matplotlib.pyplot as plt


def inkml_to_png(inkml_path, output_path):
    tree = ET.parse(inkml_path)
    root = tree.getroot()

    # Пространство имен InkML (иногда может отсутствовать, тогда используйте './/trace')
    ns = {'ink': 'http://w3.org'}
    traces = root.findall('.//ink:trace', ns)

    if not traces:
        traces = root.findall('.//trace')

    plt.figure(figsize=(8, 6))

    for trace in traces:
        # Координаты разделены запятыми, X и Y — пробелами
        points = trace.text.strip().split(',')
        x_coords = []
        y_coords = []

        for p in points:
            coords = p.strip().split()
            if len(coords) >= 2:
                x_coords.append(float(coords[0]))
                # Инвертируем Y, так как в InkML ось Y часто направлена вниз
                y_coords.append(-float(coords[1]))

        plt.plot(x_coords, y_coords, color='black', linewidth=2)

    # plt.axis('equal')
    # plt.axis('off')  # Убираем оси и рамки
    plt.savefig(output_path, bbox_inches='tight', pad_inches=0.1, dpi=300)
    plt.close()


# Пример использования
inkml_to_png('test2.inkml', 'output.png')
