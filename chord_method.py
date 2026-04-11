from random import randint

import matplotlib.pyplot as plt
import numpy as np


def chord_regular(f, a, b, eps, max_iter=1000):
    table = []
    x_previous = a
    converged = False
    x = None
    fx = None

    for i in range(1, max_iter + 1):
        fa, fb = f(a), f(b)
        x = (a * fb - b * fa) / (fb - fa)
        fx = f(x)
        difference = abs(x - x_previous)

        table.append({
            'n': i, 'a': a, 'b': b, 'x': x,
            'fa': fa, 'fb': fb, 'fx': fx, 'difference': difference,
        })

        if (i > 1 and difference <= eps) or abs(fx) <= eps:
            converged = True
            break

        if fa * fx < 0:
            b = x
        else:
            a = x
        x_previous = x

    if not converged:
        return None

    return {
        'root': x,
        'f_root': fx,
        'iterations': len(table),
        'table': table,
    }


def chord_fixed_end(f, d2f, a, b, eps, max_iter=1000):
    fa, fb = f(a), f(b)
    d2fa = d2f(a)
    d2fb = d2f(b)

    if fa * d2fa > 0:
        fixed, x, fixed_is_a = a, b, True
    elif fb * d2fb > 0:
        fixed, x, fixed_is_a = b, a, False
    else:
        return None

    table = []
    converged = False

    for i in range(1, max_iter + 1):
        f_fixed = f(fixed)
        fx = f(x)
        x_new = x - (fixed - x) / (f_fixed - fx) * fx
        fx_new = f(x_new)
        difference = abs(x_new - x)

        table.append({
            'n': i,
            'fixed': fixed,
            'x': x_new,
            'f_fixed': f_fixed,
            'fx': fx_new,
            'difference': difference,
            'x_prev': x,
            'f_x_prev': fx,
        })

        if difference <= eps or abs(fx_new) <= eps:
            converged = True
            break

        x = x_new

    if not converged:
        return None

    return {
        'root': x_new,
        'f_root': fx_new,
        'iterations': len(table),
        'table': table,
        'fixed_is_a': fixed_is_a,
        'fixed_value': fixed,
    }


def run_chord(eq, a, b, eps):
    f, d2f = eq['f'], eq['d2f']

    res_regular = chord_regular(f, a, b, eps)
    res_fixed = chord_fixed_end(f, d2f, a, b, eps)

    print_result_analytics(res_regular, res_fixed)

    best, best_res = choose_best(res_regular, res_fixed)
    if best is None:
        print("\n  Ни один подход не сошёлся. Попробуйте другой интервал/точность.")
        return False

    print_detailed(eq, a, b, eps, best, best_res, res_fixed)
    offer_save(eq, a, b, eps, best, best_res, res_fixed)
    plot_graph(f, a, b, best_res['root'], eq['name'], best_res['table'], best)

    return True


def print_result_analytics(res_regular, res_fixed):
    print("\n  Анализ двух подходов метода хорд")

    if res_regular:
        print(f"\n  Подход 1 — Обычный метод (оба конца подвижны):")
        print(f"     Корень : x* = {res_regular['root']:.6f}")
        print(f"     f(x*) = {res_regular['f_root']:.6f}")
        print(f"     Итераций: {res_regular['iterations']}")
    else:
        print("\n  Подход 1 — Обычный метод: не сошёлся.")

    if res_fixed:
        fixed_dot = 'a' if res_fixed['fixed_is_a'] else 'b'
        print(f"\n  Подход 2 — Фиксированный конец ({fixed_dot} = {res_fixed['fixed_value']}):")
        print(f"     Корень : x* = {res_fixed['root']:.6f}")
        print(f"     f(x*) = {res_fixed['f_root']:.6f}")
        print(f"     Итераций: {res_fixed['iterations']}")
    else:
        print("\n  Подход 2 — Фиксированный конец: не сошелся или не получилось выбрать фиксированный конец " +
              "по правилу f(a/b) * f''(a/b) > 0")


def choose_best(res_regular, res_fixed):
    if res_regular and res_fixed:
        iter_regular, iter_fixed = res_regular['iterations'], res_fixed['iterations']
        if iter_regular < iter_fixed:
            print(f"\n  Обычный метод выгоднее: {iter_regular} итераций против {iter_fixed}")
            return 'regular', res_regular
        elif iter_fixed < iter_regular:
            print(f"\n  Метод с выбором фиксированного конца выгоднее: {iter_fixed} итераций против {iter_regular}")
            return 'fixed', res_fixed
        else:
            print(f"\n  Одинаковое число итераций в обоих методах({iter_regular})")
            while True:
                try:
                    choise = int(input("  Выберите какой метод вывести (1 - стандартный метод, 2 - с фиксированной точкой): "))
                    if choise == 1:
                        return 'regular', res_regular
                    elif choise == 2:
                        return 'fixed', res_fixed
                    else:
                        print("  Введите цифру 1 или 2.")
                        continue
                except ValueError:
                    print("Введите только цифру 1 или 2")
    elif res_regular:
        print(f"\n  Используется обычный метод (фиксированный не сошёлся или не нашлась точка для фиксации)")
        return 'regular', res_regular
    elif res_fixed:
        print(f"\n  Используется метод с фиксированным концом (обычный не сошёлся)")
        return 'fixed', res_fixed
    return None, None


def print_detailed(eq, a, b, eps, best, best_res, res_f):
    if best == 'regular':
        print("  ПОДРОБНОЕ РЕШЕНИЕ — Обычный метод хорд")
    else:
        fl = 'a' if res_f['fixed_is_a'] else 'b'
        print(f"  ПОДРОБНОЕ РЕШЕНИЕ — Метод хорд (фикс. конец {fl} = {res_f['fixed_value']})")

    print(f"\n  Уравнение : {eq['name']}")
    print(f"  Интервал  : [{a}, {b}]")
    print(f"  Точность  : {eps}")

    if best == 'regular':
        print(f"  Формула   : xi = (ai*f(bi) - bi*f(ai)) / (f(bi) - f(ai))")
        print()
        print_table_regular(best_res['table'])
    else:
        fia = res_f['fixed_is_a']
        if fia:
            print(f"\n  f(a) * f''(a) > 0  =>  конец a зафиксирован")
            print(f"  x0 = b = {b}")
            print(f"  Формула: x(i+1) = xi - (a - xi) / (f(a) - f(xi)) * f(xi)")
        else:
            print(f"\n  f(b) * f''(b) > 0  =>  конец b зафиксирован")
            print(f"  x0 = a = {a}")
            print(f"  Формула: x(i+1) = xi - (b - xi) / (f(b) - f(xi)) * f(xi)")
        print()
        print_table_fixed(best_res['table'], fia)

    print(f"\n  Результат:")
    print(f"    Корень уравнения: x* = {best_res['root']:.6f}")
    print(f"    Значение функции в корне: f(x*) = {best_res['f_root']:.6f}")
    print(f"    Число итераций: n  = {best_res['iterations']}")


def print_table_regular(table):
    hdr = (f"  {'N':>3} | {'a':>12} | {'b':>12} | {'x':>12} |"
           f" {'f(a)':>12} | {'f(b)':>12} | {'f(x)':>12} | {'|xn-xn-1|':>12}")
    print(hdr)
    print("  " + "-" * (len(hdr) - 2))
    for r in table:
        print(
            f"  {r['n']:>3} | {r['a']:>12.6f} | {r['b']:>12.6f} | {r['x']:>12.6f} |"
            f" {r['fa']:>12.6f} | {r['fb']:>12.6f} | {r['fx']:>12.6f} | {r['difference']:>12.6f}"
        )


def print_table_fixed(table, fixed_is_a):
    fl = 'a' if fixed_is_a else 'b'
    ffl = f'f({fl})'
    hdr = (f"  {'N':>3} | {fl:>12} | {'x':>12} |"
           f" {ffl:>12} | {'f(x)':>12} | {'|xn-xn-1|':>12}")
    print(hdr)
    print("  " + "-" * (len(hdr) - 2))
    for r in table:
        print(
            f"  {r['n']:>3} | {r['fixed']:>12.6f} | {r['x']:>12.6f} |"
            f" {r['f_fixed']:>12.6f} | {r['fx']:>12.6f} | {r['difference']:>12.6f}"
        )


def offer_save(eq, a, b, eps, method_type, result, res_f):
    print(f"\n  Сохранить результаты в файл?")
    print("    1. Да")
    print("    2. Нет")
    while True:
        try:
            ch = int(input("  Ваш выбор (1-2): "))
            if ch in (1, 2):
                break
        except ValueError:
            pass

    if ch != 1:
        print("\n\n")
        return

    path = input("  Имя файла: ").strip()
    try:
        with open(path, 'w', encoding='utf-8') as out:
            out.write("МЕТОД ХОРД\n")
            out.write(f"Уравнение: {eq['name']}\n")
            out.write(f"Интервал: [{a}, {b}], eps = {eps}\n")
            if method_type == 'fixed' and res_f:
                fl = 'a' if res_f['fixed_is_a'] else 'b'
                out.write(f"Фиксированный конец: {fl} = {res_f['fixed_value']}\n")
            out.write(f"\nКорень: x* = {result['root']:.6f}\n")
            out.write(f"f(x*) = {result['f_root']:.6f}\n")
            out.write(f"Итераций: {result['iterations']}\n\n")

            if method_type == 'regular':
                out.write(
                    f"{'N':>3} | {'a':>12} | {'b':>12} | {'x':>12} |"
                    f" {'f(a)':>12} | {'f(b)':>12} | {'f(x)':>12} | {'|xn-xn-1|':>12}\n"
                )
                for r in result['table']:
                    out.write(
                        f"{r['n']:>3} | {r['a']:>12.6f} | {r['b']:>12.6f} | {r['x']:>12.6f} |"
                        f" {r['fa']:>12.6f} | {r['fb']:>12.6f} | {r['fx']:>12.6f} | {r['difference']:>12.6f}\n"
                    )
            else:
                fl = 'a' if res_f['fixed_is_a'] else 'b'
                out.write(
                    f"{'N':>3} | {fl:>12} | {'x':>12} |"
                    f" {f'f({fl})':>12} | {'f(x)':>12} | {'|xn-xn-1|':>12}\n"
                )
                for r in result['table']:
                    out.write(
                        f"{r['n']:>3} | {r['fixed']:>12.6f} | {r['x']:>12.6f} |"
                        f" {r['f_fixed']:>12.6f} | {r['fx']:>12.6f} | {r['difference']:>12.6f}\n"
                    )

        print(f"    Сохранено в: {path}")
    except IOError as e:
        print(f"    Ошибка записи: {e}")
    print("\n\n")


def plot_graph(f, a, b, root, eq_name, table, method_type):
    margin = (b - a) * 0.3
    xs = np.linspace(a - margin, b + margin, 500)
    ys = []
    for xi in xs:
        try:
            ys.append(f(xi))
        except Exception:
            ys.append(float('nan'))
    ys = np.array(ys)

    fig, ax = plt.subplots(figsize=(10, 6))

    ax.plot(xs, ys, 'b-', linewidth=2, label=eq_name)

    x_points = [row['x'] for row in table]
    y_points = [f(x) for x in x_points]
    ax.scatter(x_points, y_points, color='red', s=35, label='Точки x_i')

    ax.scatter([root], [f(root)], color='green', s=60, label=f'x* = {root:.6f}')

    ax.set_xlabel('x', fontsize=12)
    ax.set_ylabel('f(x)', fontsize=12)
    ax.set_title(f'Метод хорд: {eq_name}', fontsize=14)
    ax.legend(loc='best', fontsize=9)
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()
