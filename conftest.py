"""Фикстура для тестов общего интерфейса; на сервере используется исходная копия."""
import importlib
import pytest

def pytest_addoption(parser):
    parser.addoption('--impl', default='adapter', help='модуль проверяемой реализации')

@pytest.fixture
def impl(request):
    return importlib.import_module(request.config.getoption('--impl'))
