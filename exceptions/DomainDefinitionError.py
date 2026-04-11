class DomainDefinitionError(Exception):
    def __str__(self):
        return "Для функции задано X не из её области определения!"