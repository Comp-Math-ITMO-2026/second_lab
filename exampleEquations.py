import math

equations = [
    {
        'f': lambda x: x ** 3 - x + 4,
        'df': lambda x: 3 * x ** 2 - 1,
        'd2f': lambda x: 6 * x,
        'name': 'x^3 - x + 4 = 0',
    },
    {
        'f': lambda x: x ** 3 - 2.92 * x ** 2 + 1.435 * x + 0.791,
        'df': lambda x: 3 * x ** 2 - 5.84 * x + 1.435,
        'd2f': lambda x: 6 * x - 5.84,
        'name': 'x^3 - 2.92x^2 + 1.435x + 0.791 = 0',
    },
    {
        'f': lambda x: math.exp(x) - 3,
        'df': lambda x: math.exp(x),
        'd2f': lambda x: math.exp(x),
        'name': 'e^x - 3 = 0',
    },
    {
        'f': lambda x: math.cos(x) - x,
        'df': lambda x: -math.sin(x) - 1,
        'd2f': lambda x: -math.cos(x),
        'name': 'cos(x) - x = 0',
    },
    {
        'f': lambda x: -1.38 * x ** 3 - 5.42 * x ** 2 + 2.57 * x + 10.95,
        'df': lambda x: -4.14 * x ** 2 - 10.84 * x + 2.57,
        'd2f': lambda x: -8.28 * x - 10.84,
        'name': '-1.38x^3 - 5.42x^2 + 2.57x + 10.95 = 0',
    },
    {
        'f': lambda x: (x - 1) ** 2,
        'df': lambda x: 2 * x - 2,
        'd2f': lambda x: 2,
        'name': '(x - 1)^2 = 0',
    }
]


systems = [
    {
        "name": "{ x^2 + y^2 - 4 = 0 ; y - 3x^2 = 0 }",
        "f": lambda x, y: x ** 2 + y ** 2 - 4,
        "g": lambda x, y: y - 3 * x ** 2,
        "df_dx": lambda x, y: 2 * x,
        "df_dy": lambda x, y: 2 * y,
        "dg_dx": lambda x, y: -6 * x,
        "dg_dy": lambda x, y: 1,
        "eq1_name": "x^2 + y^2 - 4 = 0",
        "eq2_name": "y - 3x^2 = 0",
        "x_range": (-3.0, 3.0),
        "y_range": (-3.0, 3.0),
    },
    {
        "name": "{ x^2 + y^2 - 2 = 0 ; e^x + y - 1 = 0 }",
        "f": lambda x, y: x ** 2 + y ** 2 - 2,
        "g": lambda x, y: math.exp(x) + y - 1,
        "df_dx": lambda x, y: 2 * x,
        "df_dy": lambda x, y: 2 * y,
        "dg_dx": lambda x, y: math.exp(x),
        "dg_dy": lambda x, y: 1,
        "eq1_name": "x^2 + y^2 - 2 = 0",
        "eq2_name": "e^x + y - 1 = 0",
        "x_range": (-2.5, 2.5),
        "y_range": (-2.5, 2.5),
    },
    {
        "name": "{ sin(x) + y - 1 = 0 ; x + cos(y) - 1 = 0 }",
        "f": lambda x, y: math.sin(x) + y - 1,
        "g": lambda x, y: x + math.cos(y) - 1,
        "df_dx": lambda x, y: math.cos(x),
        "df_dy": lambda x, y: 1,
        "dg_dx": lambda x, y: 1,
        "dg_dy": lambda x, y: -math.sin(y),
        "eq1_name": "sin(x) + y - 1 = 0",
        "eq2_name": "x + cos(y) - 1 = 0",
        "x_range": (-3.0, 3.0),
        "y_range": (-3.0, 3.0),
    },
]
