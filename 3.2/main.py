from fastapi import FastAPI
from typing import Optional

app = FastAPI()

# Пример данных
sample_products = [
    {"product_id": 123, "name": "Smartphone", "category": "Electronics", "price": 599.99},
    {"product_id": 456, "name": "Phone Case", "category": "Accessories", "price": 19.99},
    {"product_id": 789, "name": "Iphone", "category": "Electronics", "price": 1299.99},
    {"product_id": 101, "name": "Headphones", "category": "Accessories", "price": 99.99},
    {"product_id": 202, "name": "Smartwatch", "category": "Electronics", "price": 299.99}
]

# Для быстрого поиска по ID
products_dict = {p["product_id"]: p for p in sample_products}


@app.get("/products/search")
async def search_products(
    keyword: str,
    category: Optional[str] = None,
    limit: int = 10
):
    results = []
    for product in sample_products:
        # Поиск по ключевому слову в названии (без учёта регистра)
        if keyword.lower() in product["name"].lower():
            # Фильтр по категории, если указана
            if category and product["category"].lower() != category.lower():
                continue
            results.append(product)
    
    # Ограничиваем количество результатов
    return results[:limit]

# Потом маршрут с параметром пути
@app.get("/product/{product_id}")
async def get_product(product_id: int):
    if product_id in products_dict:
        return products_dict[product_id]
    return {"error": "Product not found"}
