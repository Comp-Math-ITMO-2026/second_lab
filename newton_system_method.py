import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

from exceptions.DomainDefinitionError import DomainDefinitionError
from exampleEquations import systems


def run_newton_system():
    system = select_system()
    x0, y0, eps = input_initial_data()

    print("\n  Метод Ньютона для системы нелинейных уравнений")
    print(f"  Система: {system['name']}")
    print(f"  Начальное приближение: x0 = {x0:.6f}, y0 = {y0:.6f}")
    print(f"  Точность: epsilon = {eps}")

    result = solve_newton_system(system, x0, y0, eps)
    if result is None:
        print("  Метод не сошёлся или матрица Якоби вырождена на одной из итераций.")
        return False

    print_detailed(system, result, eps)
    offer_save(system, result, eps)
    plot_system_graph(system, result)
    return True


def select_system():
    print("\n  Выберите систему нелинейных уравнений:")
    for i, system in enumerate(systems, 1):
        print(f"    {i}. {system['name']}")

    while True:
        try:
            number = int(input(f"\n  Ваш выбор (1-{len(systems)}): "))
            if 1 <= number <= len(systems):
                return systems[number - 1]
            print(f"    Введите вариант от 1 до {len(systems)}.")
        except ValueError:
            print("    Некорректный ввод. Введите номер системы.")


def input_initial_data():
    while True:
        try:
            x0 = float(input("\n  Начальное приближение x0 = "))
            y0 = float(input("  Начальное приближение y0 = "))
            eps = float(input("  Точность epsilon = "))
            if eps <= 0:
                print("    Ошибка: epsilon должно быть > 0.")
                continue
            return x0, y0, eps
        except ValueError:
            print("    Ошибка: введите числа (через точку для дробной части).")


def solve_newton_system(system, x0, y0, eps, max_iter=100):
    f = system["f"]
    g = system["g"]
    df_dx = system["df_dx"]
    df_dy = system["df_dy"]
    dg_dx = system["dg_dx"]
    dg_dy = system["dg_dy"]

    x_i = x0
    y_i = y0
    table = []

    for n in range(1, max_iter + 1):
        try:
            f_value = f(x_i, y_i)
            g_value = g(x_i, y_i)
            a11 = df_dx(x_i, y_i)
            a12 = df_dy(x_i, y_i)
            a21 = dg_dx(x_i, y_i)
            a22 = dg_dy(x_i, y_i)
        except DomainDefinitionError:
            return None

        det_j = a11 * a22 - a12 * a21
        if abs(det_j) < 0.000000000001:
            return None

        delta_x = (-f_value * a22 + a12 * g_value) / det_j
        delta_y = (-a11 * g_value + f_value * a21) / det_j

        x_next = x_i + delta_x
        y_next = y_i + delta_y

        err_x = abs(x_next - x_i)
        err_y = abs(y_next - y_i)

        table.append(
            {
                "n": n,
                "x_i": x_i,
                "y_i": y_i,
                "f_value": f_value,
                "g_value": g_value,
                "delta_x": delta_x,
                "delta_y": delta_y,
                "x_next": x_next,
                "y_next": y_next,
                "err_x": err_x,
                "err_y": err_y,
            }
        )

        if err_x <= eps and err_y <= eps:
            try:
                f_root = f(x_next, y_next)
                g_root = g(x_next, y_next)
            except DomainDefinitionError:
                return None
            return {
                "x": x_next,
                "y": y_next,
                "f_root": f_root,
                "g_root": g_root,
                "iterations": n,
                "table": table,
                "x0": x0,
                "y0": y0,
            }

        x_i = x_next
        y_i = y_next

    return None


def print_detailed(system, result, eps):
    print("\n  ПОДРОБНОЕ РЕШЕНИЕ — Метод Ньютона для системы")
    print(f"  Система: {system['name']}")
    print(f"  Критерий остановки: |x(i+1)-x(i)| <= epsilon и |y(i+1)-y(i)| <= epsilon")
    print(f"  epsilon = {eps}")
    print_table(result["table"])

    print("\n  Результат:")
    print(f"    x = {result['x']:.6f}")
    print(f"    y = {result['y']:.6f}")
    print(f"    Итераций: {result['iterations']}")
    print(f"    Проверка: f(x, y) = {result['f_root']:.6f}, g(x, y) = {result['g_root']:.6f}")

    if abs(result["f_root"]) <= eps and abs(result["g_root"]) <= eps:
        print("    Решение прошло проверку корректности: |f(x,y)| <= epsilon и |g(x,y)| <= epsilon.")
    else:
        print("    Внимание: проверка корректности не пройдена для заданной epsilon.")


def print_table(table):
    header = (
        f"  {'N':>3} | {'x_i':>10} | {'y_i':>10} | {'Δx':>10} | {'Δy':>10} | "
        f"{'x_(i+1)':>10} | {'y_(i+1)':>10} | {'|Δx|':>10} | {'|Δy|':>10}"
    )
    print("\n" + header)
    print("  " + "-" * (len(header) - 2))

    for row in table:
        print(
            f"  {row['n']:>3} | {row['x_i']:>10.6f} | {row['y_i']:>10.6f} | {row['delta_x']:>10.6f} | {row['delta_y']:>10.6f} | "
            f"{row['x_next']:>10.6f} | {row['y_next']:>10.6f} | {row['err_x']:>10.6f} | {row['err_y']:>10.6f}"
        )


def offer_save(system, result, eps):
    print("\n  Сохранить результаты в файл?")
    print("    1. Да")
    print("    2. Нет")
    while True:
        try:
            choice = int(input("  Ваш выбор (1-2): "))
            if choice in (1, 2):
                break
        except ValueError:
            pass

    if choice != 1:
        print("\n")
        return

    path = input("  Имя файла: ").strip()
    try:
        with open(path, "w", encoding="utf-8") as out:
            out.write("МЕТОД НЬЮТОНА ДЛЯ СИСТЕМЫ НЕЛИНЕЙНЫХ УРАВНЕНИЙ\n")
            out.write(f"Система: {system['name']}\n")
            out.write(f"x0 = {result['x0']:.6f}, y0 = {result['y0']:.6f}, epsilon = {eps}\n\n")
            out.write(f"Решение: x = {result['x']:.6f}, y = {result['y']:.6f}\n")
            out.write(f"f(x,y) = {result['f_root']:.6f}, g(x,y) = {result['g_root']:.6f}\n")
            out.write(f"Итераций: {result['iterations']}\n\n")
            out.write(
                f"{'N':>3} | {'x_i':>10} | {'y_i':>10} | {'Δx':>10} | {'Δy':>10} | "
                f"{'x_(i+1)':>10} | {'y_(i+1)':>10} | {'|Δx|':>10} | {'|Δy|':>10}\n"
            )
            for row in result["table"]:
                out.write(
                    f"{row['n']:>3} | {row['x_i']:>10.6f} | {row['y_i']:>10.6f} | {row['delta_x']:>10.6f} | {row['delta_y']:>10.6f} | "
                    f"{row['x_next']:>10.6f} | {row['y_next']:>10.6f} | {row['err_x']:>10.6f} | {row['err_y']:>10.6f}\n"
                )
        print(f"    Сохранено в: {path}")
    except IOError as error:
        print(f"    Ошибка записи: {error}")
    print("\n")


def plot_system_graph(system, result):
    f = system["f"]
    g = system["g"]
    x_min, x_max = system["x_range"]
    y_min, y_max = system["y_range"]

    x_grid = np.linspace(x_min, x_max, 400)
    y_grid = np.linspace(y_min, y_max, 400)
    x_mesh, y_mesh = np.meshgrid(x_grid, y_grid)

    f_values = np.vectorize(f)(x_mesh, y_mesh)
    g_values = np.vectorize(g)(x_mesh, y_mesh)

    fig, ax = plt.subplots(figsize=(9, 7))

    ax.contour(x_mesh, y_mesh, f_values, levels=[0], colors="blue", linewidths=2)
    ax.contour(x_mesh, y_mesh, g_values, levels=[0], colors="red", linewidths=2)

    points_x = [row["x_i"] for row in result["table"]]
    points_y = [row["y_i"] for row in result["table"]]
    iter_scatter = ax.scatter(points_x, points_y, color="black", s=30, label="Точки итераций")
    solution_scatter = ax.scatter([result["x"]], [result["y"]], color="green", s=60, label="Решение")

    ax.set_title("Система нелинейных уравнений: метод Ньютона")
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_xlim(x_min, x_max)
    ax.set_ylim(y_min, y_max)
    ax.grid(True, alpha=0.3)
    legend_handles = [
        Line2D([0], [0], color="blue", lw=2, label=system["eq1_name"]),
        Line2D([0], [0], color="red", lw=2, label=system["eq2_name"]),
        iter_scatter,
        solution_scatter,
    ]
    ax.legend(handles=legend_handles)
    plt.tight_layout()
    plt.show()
