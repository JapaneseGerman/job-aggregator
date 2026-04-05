import pytest
from parser import parse_salary, get_experience_level, get_language_requirement

def test_parse_salary():
    """Тест парсинга зарплаты"""
    salary, min_sal, max_sal = parse_salary("¥5,000,000 - ¥8,000,000")
    # Проверяем что числа правильные, а формат может быть разным
    assert min_sal == 5000000
    assert max_sal == 8000000
    assert "5,000,000" in salary
    assert "8,000,000" in salary

def test_parse_salary_single():
    """Тест парсинга одиночной зарплаты"""
    salary, min_sal, max_sal = parse_salary("¥6,000,000")
    assert min_sal == 6000000
    assert "6,000,000" in salary

def test_parse_salary_no_numbers():
    """Тест парсинга без чисел"""
    salary, min_sal, max_sal = parse_salary("Negotiable")
    assert salary is None
    assert min_sal is None
    assert max_sal is None

def test_get_experience_level():
    """Тест определения уровня опыта"""
    assert get_experience_level("Junior Python Developer", "") == "Entry / Junior"
    assert get_experience_level("Senior Engineer", "") == "Senior"
    assert get_experience_level("Software Engineer", "") == "Mid-Level"

def test_get_language_requirement():
    """Тест определения языка"""
    desc = "Japanese and English required"
    assert "Bilingual" in get_language_requirement(desc)
    
    desc = "English only"
    assert "English Only" in get_language_requirement(desc)
    
    desc = "日本語で応募してください"
    assert "日本語" in get_language_requirement(desc)